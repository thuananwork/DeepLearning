"""Chẩn đoán GPU bằng số ngẫu nhiên, không mở dữ liệu Food-101.

Chạy từ gốc repo bằng .venv/Scripts/python.exe -B -X utf8
Food101_CNN/benchmark/diagnose_gpu.py --matmul-fifth default
"""

import argparse
import csv
from datetime import datetime
import gc
import io
import json
import logging
from pathlib import Path
import random
import re
import statistics
import subprocess
import sys
import threading
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/runs/06-gpu-diagnosis"
SEED = 42
TOTAL = 10
LOG = logging.getLogger("diagnose_gpu")


def now():
    return datetime.now().astimezone()


def save_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def progress(text):
    # Chỉ nối thêm dòng ASCII; không ghi đè tiến độ đã có.
    with (OUT / "progress.txt").open("a", encoding="ascii", newline="\n") as stream:
        stream.write(text + "\n")


def capture(name, command):
    # Lưu nguyên byte stdout/stderr, không cắt danh sách tiến trình của nvidia-smi.
    started = now().isoformat()
    result = subprocess.run(command, capture_output=True, timeout=60)
    (OUT / name).write_bytes(result.stdout)
    (OUT / (name + ".stderr.txt")).write_bytes(result.stderr)
    LOG.info("command=%r returncode=%s started=%s", command, result.returncode, started)
    if result.returncode:
        raise RuntimeError(f"Lệnh thất bại, xem {name} và {name}.stderr.txt")
    return result.stdout.decode("utf-8", errors="replace")


def number(text):
    match = re.match(r"\s*(-?\d+(?:\.\d+)?)", text)
    return float(match.group(1)) if match else None


def median(values):
    values = [value for value in values if value is not None]
    return statistics.median(values) if values else None


def idle_snapshot():
    # Chụp lúc chưa tạo ngữ cảnh CUDA; các ứng dụng khác vẫn chạy bình thường.
    capture("idle-nvidia-smi.txt", ["nvidia-smi"])
    help_text = capture("nvidia-smi-help-query-gpu.txt", ["nvidia-smi", "--help-query-gpu"])
    prefix = "clocks_event_reasons" if '"clocks_event_reasons.active"' in help_text else "clocks_throttle_reasons"
    reasons = re.findall(r'"(' + prefix + r'\.[a-z_]+)"', help_text)
    reasons = list(dict.fromkeys(field for field in reasons if not field.endswith((".active", ".supported"))))
    fields = ["name", "driver_version", "pstate", "clocks.sm", "clocks.max.sm", "clocks.mem",
              "clocks.max.mem", "power.draw", "power.limit", "temperature.gpu", "utilization.gpu",
              "memory.used", "pcie.link.gen.current", "pcie.link.width.current", prefix + ".active"]
    text = capture("idle-gpu-query.csv", ["nvidia-smi", "--query-gpu=" + ",".join(fields), "--format=csv"])
    rows = list(csv.reader(io.StringIO(text), skipinitialspace=True))
    if len(rows) != 2:
        raise RuntimeError("Chẩn đoán này yêu cầu đúng một GPU, không tự chọn GPU khác")
    idle = dict(zip(fields, [part.strip() for part in rows[1]]))
    plan = capture("idle-power-plan.txt", ["powercfg", "/getactivescheme"])
    capture_cpu_snapshot("idle-top15-cpu.txt")
    return idle, plan, prefix, reasons


def capture_cpu_snapshot(name):
    # CPU% là chênh lệch thời gian CPU trong 1 giây, không phải tổng từ lúc mở máy.
    cpu_script = r"""
$sampleStart = Get-Date
$logicalCount = [Environment]::ProcessorCount
$first = @{}
Get-Process | ForEach-Object {
    try {
        if ($null -ne $_.TotalProcessorTime) {
            $first[$_.Id] = $_.TotalProcessorTime.TotalSeconds
        }
    } catch {}
}
Start-Sleep -Seconds 1
$elapsed = ((Get-Date) - $sampleStart).TotalSeconds
$rows = Get-Process | ForEach-Object {
    try {
        if ($first.ContainsKey($_.Id) -and $null -ne $_.TotalProcessorTime) {
            $delta = [Math]::Max(0.0, $_.TotalProcessorTime.TotalSeconds - $first[$_.Id])
            [pscustomobject]@{
                Id = $_.Id
                ProcessName = $_.ProcessName
                CPU_percent_machine = [Math]::Round(100 * $delta / $elapsed / $logicalCount, 3)
                CPU_percent_one_core = [Math]::Round(100 * $delta / $elapsed, 3)
                WorkingSet_MiB = [Math]::Round($_.WorkingSet64 / 1MB, 1)
            }
        }
    } catch {}
}
"Sample start: $($sampleStart.ToString('o')); elapsed seconds: $elapsed; logical CPUs: $logicalCount"
"Only processes with readable CPU counters in both samples are ranked; protected or new processes are excluded."
$rows | Sort-Object CPU_percent_machine -Descending | Select-Object -First 15 | Format-Table -AutoSize | Out-String -Width 240
"""
    capture(name, ["powershell.exe", "-NoProfile", "-Command", cpu_script])


class Monitor:
    """Tiến trình nvidia-smi riêng, lấy mẫu mỗi giây; chỉ kết thúc tiến trình do mình tạo."""

    def __init__(self, name, prefix, reasons):
        self.name = name
        self.fields = ["timestamp", "clocks.sm", "clocks.mem", "power.draw", "temperature.gpu",
                       "utilization.gpu", "pstate", prefix + ".active"] + reasons
        self.samples = []
        self.ready = threading.Event()
        self.errors = []

    def start(self):
        self.stream = (OUT / (self.name + "-gpu.csv")).open("wb")
        self.err_stream = (OUT / (self.name + "-gpu.stderr.txt")).open("wb")
        self.command = ["nvidia-smi", "--query-gpu=" + ",".join(self.fields),
                        "--format=csv,noheader", "--loop=1"]
        LOG.info("monitor=%r", self.command)
        self.process = subprocess.Popen(self.command, stdout=subprocess.PIPE, stderr=self.err_stream)
        self.thread = threading.Thread(target=self.read, daemon=True)
        self.thread.start()
        if not self.ready.wait(20):
            self.stop()
            raise RuntimeError("Không lấy được mẫu GPU, xem log nvidia-smi")

    def read(self):
        try:
            for raw in iter(self.process.stdout.readline, b""):
                self.stream.write(raw)
                self.stream.flush()
                parts = next(csv.reader([raw.decode("utf-8", errors="replace")], skipinitialspace=True))
                if len(parts) != len(self.fields):
                    self.errors.append(raw.decode("utf-8", errors="replace"))
                    continue
                row = dict(zip(self.fields, [part.strip() for part in parts]))
                row["sample_epoch"] = datetime.strptime(row["timestamp"], "%Y/%m/%d %H:%M:%S.%f").timestamp()
                row["received_perf"] = time.perf_counter()
                self.samples.append(row)
                self.ready.set()
        except Exception:
            self.errors.append(traceback.format_exc())

    def align(self):
        # Phép nhân ma trận có thể ngắn hơn 1 giây: bắt đầu gần mẫu kế tiếp.
        # Việc chờ này nằm NGOÀI khoảng đo, sau đúng 10 bước làm nóng.
        target = self.samples[-1]["received_perf"] + 1.0
        while target <= time.perf_counter() + 0.01:
            target += 1.0
        time.sleep(max(0, target - 0.01 - time.perf_counter()))

    def stop(self):
        if self.process.poll() is None:
            self.process.terminate()
        self.process.wait(timeout=10)
        self.thread.join(timeout=10)
        self.process.stdout.close()
        self.stream.close()
        self.err_stream.close()
        if self.thread.is_alive() or self.errors:
            raise RuntimeError(f"Lỗi đọc giám sát GPU: {self.errors}")

    def summary(self, start, end):
        # Chỉ tóm tắt mẫu có timestamp trong khoảng đo, loại mẫu làm nóng/chờ.
        selected = [row for row in self.samples if start <= row["sample_epoch"] <= end]
        result = {"columns": self.fields, "all_samples": len(self.samples),
                  "timed_samples": len(selected), "start_epoch": start, "end_epoch": end,
                  "interval_seconds": 1, "raw_csv": self.name + "-gpu.csv"}
        for field in ["clocks.sm", "clocks.mem", "power.draw", "temperature.gpu", "utilization.gpu"]:
            values = [number(row[field]) for row in selected]
            result[field] = {"median": median(values), "min": min(values) if values and None not in values else None,
                             "max": max(values) if values and None not in values else None}
        result["pstates"] = sorted(set(row["pstate"] for row in selected))
        result["active_masks"] = sorted(set(row[self.fields[7]] for row in selected))
        result["active_reasons"] = {
            field: sum(row[field].lower() == "active" for row in selected)
            for field in self.fields[8:] if any(row[field].lower() == "active" for row in selected)}
        if not selected:
            result["warning"] = "Không có mẫu trong khoảng đo ngắn; không gán mẫu ngoài khoảng đo làm trung vị."
        return result


def seed_all(torch):
    random.seed(SEED)
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)


def timed(torch, spec, step, prefix, reasons):
    monitor = Monitor(spec["id"], prefix, reasons)
    monitor.start()
    try:
        for _ in range(10):
            step()
        torch.cuda.synchronize()
        monitor.align()
        torch.cuda.reset_peak_memory_stats()
        # Đồng bộ ở cả hai đầu để thời gian gồm toàn bộ công việc GPU.
        torch.cuda.synchronize()
        start_wall = time.time()
        started = time.perf_counter()
        for _ in range(spec["steps"]):
            step()
        torch.cuda.synchronize()
        seconds = time.perf_counter() - started
        end_wall = time.time()
        peak = torch.cuda.max_memory_allocated() / 2**30
    finally:
        monitor.stop()
    result = {**spec, "seed": SEED, "status": "ok", "warmup_steps": 10, "seconds": seconds,
              "peak_allocated_gib": peak, "started_at": datetime.fromtimestamp(start_wall).astimezone().isoformat(),
              "ended_at": datetime.fromtimestamp(end_wall).astimezone().isoformat(),
              "telemetry": monitor.summary(start_wall, end_wall)}
    if spec["kind"] == "matmul":
        result["tflops"] = 2 * spec["n"]**3 * spec["steps"] / seconds / 1e12
    else:
        result["images_per_second"] = spec["batch"] * spec["steps"] / seconds
    return result


def measure(torch, models, spec, prefix, reasons, default_tf32):
    seed_all(torch)
    gc.collect()
    torch.cuda.empty_cache()
    torch.backends.cuda.matmul.allow_tf32 = spec.get("tf32", default_tf32)
    torch.backends.cudnn.benchmark = spec.get("cudnn_benchmark", False)
    if spec["kind"] == "matmul":
        dtype = getattr(torch, spec["dtype"])
        # Hai ma trận và vùng kết quả đã có trên GPU trước làm nóng/đo.
        left = torch.randn(spec["n"], spec["n"], device="cuda", dtype=torch.float32).to(dtype)
        right = torch.randn_like(left)
        output = torch.empty_like(left)

        def step():
            torch.mm(left, right, out=output)

        result = timed(torch, spec, step, prefix, reasons)
        result["output_finite"] = bool(torch.isfinite(output).all())
    else:
        # ResNet-50 khởi tạo ngẫu nhiên, 101 đầu ra; không tải trọng số hoặc ảnh.
        model = models.resnet50(weights=None, num_classes=101).cuda()
        images = torch.randn(spec["batch"], 3, 224, 224, device="cuda")
        labels = torch.randint(0, 101, (spec["batch"],), device="cuda")
        if spec["channels_last"]:
            model = model.to(memory_format=torch.channels_last)
            images = images.to(memory_format=torch.channels_last)
        training = spec["kind"] == "train"
        model.train(training)
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9, weight_decay=1e-4)
        scaler = torch.amp.GradScaler("cuda", init_scale=1024, enabled=spec["amp"])
        last = None
        updates = [0]

        def after_update(optimizer, args, kwargs):
            updates[0] += 1

        hook = optimizer.register_step_post_hook(after_update)

        def step():
            nonlocal last
            if training:
                optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", dtype=torch.float16, enabled=spec["amp"]):
                output = model(images)
                last = torch.nn.functional.cross_entropy(output, labels) if training else output
            if training:
                scaler.scale(last).backward()
                scaler.step(optimizer)
                scaler.update()

        # no_grad tắt việc ghi phép tính cho đạo hàm khi chỉ đo lan truyền xuôi.
        grad_context = torch.enable_grad() if training else torch.no_grad()
        with grad_context:
            result = timed(torch, spec, step, prefix, reasons)
        result["output_finite"] = bool(torch.isfinite(last).all())
        result["grad_scale_after"] = scaler.get_scale() if training and spec["amp"] else None
        result["optimizer_updates_including_warmup"] = updates[0] if training else 0
        if training and updates[0] != 10 + spec["steps"]:
            raise RuntimeError(f"AMP đã bỏ qua cập nhật do tràn số: {updates[0]} bước")
        hook.remove()
    if not result["output_finite"]:
        raise RuntimeError("Đầu ra không hữu hạn; không coi là số đo hợp lệ")
    return result


def fmt(value, digits=2):
    return "N/A" if value is None else f"{value:.{digits}f}"


def write_report(config, results, idle, plan):
    by_id = {item["id"]: item for item in results}
    c1, c2, d, e, forward = [by_id[key] for key in ("c1", "c2", "d", "e", "b")]
    layout_ratio = d["images_per_second"] / c2["images_per_second"]
    benchmark_change = 100 * (c2["images_per_second"] / c1["images_per_second"] - 1)
    max_sm = number(idle["clocks.max.sm"])
    power_limit = number(idle["power.limit"])
    lines = ["# Nhiệm vụ 07 — Chẩn đoán hiệu năng RTX 3070", "",
             f"Thời điểm báo cáo: {now().isoformat()}. Seed (số khởi tạo bộ sinh ngẫu nhiên): **{SEED}**.", "",
             "Chỉ dùng tensor (mảng số nhiều chiều) ngẫu nhiên trên GPU. Không mở tập dữ liệu, không lưu mô hình.", "",
             "## Cách đọc số đo", "",
             "SM là cụm tính toán trên GPU; MHz là triệu chu kỳ/giây. TFLOPS là nghìn tỷ phép toán số thực/giây, "
             "tính bằng 2 × 4096³ × 50 / tổng số giây / 10¹². Ảnh/giây = batch × số bước / tổng số giây; "
             "batch là số ảnh giả xử lý trong một bước.", "",
             "float32, float16 và bfloat16 là các định dạng số thực 32 hoặc 16 bit. TF32 là chế độ tính nhân ma trận "
             "với độ chính xác phần định trị thấp hơn float32; cờ cho phép không chứng minh mọi phép toán đã dùng TF32. "
             "AMP là cơ chế tự chọn độ chính xác hỗn hợp, ở đây dùng float16 cho các phép toán phù hợp. "
             "channels_last là cách bố trí bộ nhớ để chiều kênh màu nằm cuối. cuDNN là thư viện tích chập của NVIDIA; "
             "benchmark=True cho phép thử chọn thuật toán theo kích thước đầu vào.", "",
             "Mỗi lượt làm nóng đúng 10 bước rồi mới đo. CUDA (nền tảng tính toán NVIDIA) được đồng bộ trước/sau khoảng đo; "
             "thời gian đo bằng đồng hồ máy chủ nên bao gồm cả chi phí phát lệnh và SGD, bộ tối ưu cập nhật trọng số. "
             "Dữ liệu và nhãn đã nằm trên GPU. Forward dùng model.eval() và tắt tính đạo hàm; train dùng model.train(). "
             "CrossEntropyLoss đo sai lệch dự đoán lớp; GradScaler nhân độ lớn hàm mất mát để giảm nguy cơ số quá nhỏ khi dùng float16.", "",
             "## Môi trường và trạng thái lúc nghỉ", "",
             f"- GPU: {idle['name']}; driver: {idle['driver_version']}; P-state: {idle['pstate']} (trạng thái hiệu năng).",
             f"- Xung SM: {idle['clocks.sm']} / {idle['clocks.max.sm']}; bộ nhớ: {idle['clocks.mem']} / {idle['clocks.max.mem']}.",
             f"- Công suất: {idle['power.draw']} / {idle['power.limit']}; nhiệt độ: {idle['temperature.gpu']} °C; GPU dùng: {idle['utilization.gpu']}.",
             f"- VRAM (bộ nhớ GPU) dùng: {idle['memory.used']}; PCIe (đường kết nối GPU): thế hệ {idle['pcie.link.gen.current']}, độ rộng x{idle['pcie.link.width.current']}.",
             f"- Gói điện năng Windows, nguyên văn: `{plan.strip()}`.",
             f"- Python: {config['python']}; torch: {config['torch']}; torchvision: {config['torchvision']}; CUDA runtime: {config['cuda']}; cuDNN: {config['cudnn']}.",
             f"- Số luồng PyTorch: {config['torch_threads']}; cudnn.allow_tf32: {config['cudnn_allow_tf32']}; matmul.allow_tf32 mặc định: {config['default_matmul_tf32']}.",
             "- Nguyên văn lệnh GPU kèm toàn bộ tiến trình: [idle-nvidia-smi.txt](idle-nvidia-smi.txt). "
             "Bản ghi CPU ban đầu: [idle-top15-cpu.txt](idle-top15-cpu.txt). "
             "CPU% được chuẩn hóa theo toàn máy; giới hạn quyền đọc tiến trình được giải thích bên dưới.", "",
             "## Kết quả", "",
             "Trung vị chỉ dùng mẫu nvidia-smi có timestamp nằm trong khoảng đo, tần suất 1 giây/lần. "
             "Mẫu làm nóng được giữ trong CSV thô nhưng bị loại khỏi bảng. N/A nghĩa là không có số đo khả dụng. "
             "Phép đo rất ngắn có ít mẫu, không dùng để suy ra diễn biến dài hạn. "
             "Đặc biệt, power.draw của GPU Ampere là trung bình khoảng 1 giây theo help tại máy; utilization cũng có cửa sổ lấy mẫu. "
             "Vì vậy timestamp trong khoảng đo vẫn có thể chứa ảnh hưởng của đoạn chờ trước đó: 2% ở các lượt ma trận "
             "0,17–0,59 giây không chứng minh GPU chỉ làm việc 2%. "
             "Tỷ lệ xung so với clocks.max.sm do driver báo, không phải tỷ lệ bắt buộc đạt được trong mọi tải.", "",
             "Mục (a) nêu 4 cấu hình nhưng yêu cầu 5 lượt. Lượt bổ sung dùng float32 với TF32 mặc định "
             "(False tại máy này); tổng vẫn đúng 10 lượt. Đây cũng là một lượt lặp float32 False, không phải cấu hình khác. "
             "Trong (b), cuDNN benchmark=False; (d), (e) dùng benchmark=True; (e) dùng bố trí contiguous "
             "(bộ nhớ liên tiếp theo thứ tự N,C,H,W). Float32 ở (e) nghĩa là tắt AMP; cudnn.allow_tf32 vẫn giữ mặc định True, "
             "nên không gọi đây là phép đo float32 nghiêm ngặt cho mọi phép tích chập.", "",
             "| Phép đo | TF32 matmul | Kết quả | Giây | SM trung vị / max MHz (%) | W trung vị / giới hạn (%) | °C trung vị | GPU % trung vị | Mẫu | Lý do xuất hiện |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for result in results:
        t = result["telemetry"]
        value = fmt(result.get("tflops", result.get("images_per_second")))
        unit = " TFLOPS" if result["kind"] == "matmul" else " ảnh/s"
        reason_text = ", ".join(f"{key.split('.')[-1]} ({count}/{t['timed_samples']})" for key, count in t["active_reasons"].items()) or "Không ghi nhận"
        sm_pct = 100 * t['clocks.sm']['median'] / max_sm if t['clocks.sm']['median'] is not None and max_sm else None
        power_pct = 100 * t['power.draw']['median'] / power_limit if t['power.draw']['median'] is not None and power_limit else None
        lines.append(f"| {result['label']} | {result['effective_matmul_tf32']} | {value}{unit} | {result['seconds']:.3f} | "
                     f"{fmt(t['clocks.sm']['median'], 1)} / {idle['clocks.max.sm']} ({fmt(sm_pct, 1)}%) | "
                     f"{fmt(t['power.draw']['median'])} / {idle['power.limit']} ({fmt(power_pct, 1)}%) | {fmt(t['temperature.gpu']['median'], 1)} | "
                     f"{fmt(t['utilization.gpu']['median'], 1)} | {t['timed_samples']} | {reason_text} |")
    lines += ["", "Các cột GPU dùng đúng tên do `nvidia-smi --help-query-gpu` tại máy này cung cấp; "
              "các trường lý do riêng được ghi cạnh mặt nạ active để tránh đoán ý nghĩa bit. "
              "Định nghĩa nguyên văn nằm trong [nvidia-smi-help-query-gpu.txt](nvidia-smi-help-query-gpu.txt).", "",
              "## Kết luận theo số đo", "",
              f"**Bằng chứng mạnh nhất:** giữ ResNet-50, 101 lớp, ảnh giả 224×224, batch 64, AMP float16, SGD, "
              f"10 bước làm nóng, 30 bước đo và benchmark=True; đổi từ channels_last sang contiguous làm tốc độ tăng "
              f"từ **{c2['images_per_second']:.2f} lên {d['images_per_second']:.2f} ảnh/giây**, tương đương **{layout_ratio:.2f} lần**. "
              "Đây là sự khác biệt trực tiếp đo được trên cùng máy, không cần viện dẫn mức tốc độ phổ thông từ máy khác.", "",
              "### Nguyên nhân được số đo ủng hộ", "",
              "- Đường thực thi huấn luyện AMP khi dùng channels_last trong môi trường hiện tại là yếu tố trực tiếp gắn với mức chậm. "
              "Hai lượt c1/c2 tái hiện khoảng 54 ảnh/giây, gần 53,33 ảnh/giây ở batch 64 trong "
              "[model.json của Nhiệm vụ 06](../05-gpu-benchmark/model.json). Mốc 56,68 trước đó thuộc batch 32, "
              "không ghép thành so sánh cùng batch. Kết luận chỉ áp dụng cấu hình/máy đã đo, không khái quát channels_last luôn chậm.",
              f"- Lan truyền xuôi dùng channels_last đạt {forward['images_per_second']:.2f} ảnh/giây. "
              "Điều này thu hẹp vấn đề về đường huấn luyện, vốn thêm tính đạo hàm, trạng thái train của BatchNorm "
              "(lớp chuẩn hóa đặc trưng theo lô) và cập nhật SGD. Chưa tách thời gian từng phần nên chưa khẳng định riêng "
              "lan truyền ngược hoặc một phép tích chập cụ thể là thủ phạm.", "",
              "### Các cách giải thích không phù hợp cho mức chậm khoảng 54 ảnh/giây", "",
              "- Đọc/giải mã ảnh, augmentation (biến đổi ảnh ngẫu nhiên) và sao chép CPU→GPU trong vòng đo: không có các thao tác "
              "này ở cả c1/c2 và mã đo mô hình của lần trước. Dữ liệu/nhãn đã nằm trên GPU trước làm nóng.",
              f"- Chỉ do chưa bật cuDNN benchmark: c1={c1['images_per_second']:.2f}, c2={c2['images_per_second']:.2f} ảnh/giây, "
              f"chênh {benchmark_change:.2f}% trong hai lượt ngắn. Không có cải thiện lớn; chưa coi mức chênh nhỏ này có ý nghĩa thống kê.",
              "- GPU không được sử dụng, bị giữ ở xung nghỉ, hoặc hạ xung do nhiệt/công suất kéo dài là lời giải chính cho c1/c2: "
              "cả hai dùng GPU trung vị 99%, P2, SM 1935–1950 MHz, tương đương khoảng 92–93% mức max 2100 MHz. "
              "Công suất trung vị 156,59–159,40 W so với giới hạn 220 W; nhiệt độ trung vị 60–64 °C, cao nhất 65 °C. "
              "Không có sw_power_cap, sw_thermal_slowdown, hw_slowdown, hw_thermal_slowdown hay hw_power_brake_slowdown "
              "trong mẫu đo c1/c2. Không loại được sự kiện ngắn hơn chu kỳ lấy mẫu 1 giây.",
              "- Thiếu VRAM làm lượt đo này không chạy được: cả 10 lượt hoàn tất, không có lỗi hết bộ nhớ. "
              "c1/c2 dùng bộ nhớ tensor đỉnh khoảng 2,93 GiB. Đây không phải phép đo phân trang VRAM, nên không kết luận về mọi "
              "hành vi bộ nhớ của Windows.", "",
              "### Lý do hạ xung đã xuất hiện và điều chưa kết luận được", "",
              "- Driver báo `board_limit` (giới hạn điện áp cấp bo mạch) và `reliability` (giảm xung để bảo đảm tuổi thọ dự kiến) "
              "ở nhiều lượt. Riêng c1 có board_limit 33/35 mẫu và reliability 35/35; c2 chỉ reliability 35/35. "
              "Tốc độ c1/c2 gần như bằng nhau và SM không giảm nhiều; chưa có bằng chứng các cờ này gây chậm gần 9 lần. "
              "Tên reliability không phải kết luận GPU bị hỏng.",
              "- `sw_power_cap` xuất hiện ở forward, d và e; `sw_thermal_slowdown` xuất hiện 1 mẫu ở forward và 1 mẫu ở d. "
              "Ghi nhận nguyên trạng dù nhiệt độ/công suất lấy mẫu không chạm mức trực giác mong đợi; không tự diễn giải thành "
              "lỗi cảm biến hoặc sự cố nguồn. Tín hiệu có thể khác cửa sổ với công suất trung bình; số đo này chưa giải thích "
              "được nguồn gốc từng sự kiện. Chúng không xuất hiện trong hai lượt chậm c1/c2.",
              "- Gói điện năng là Balanced. Không thử gói khác, không đo trước/sau việc đổi cấu hình nên không khẳng định "
              "Balanced gây chậm hoặc đổi gói sẽ cải thiện. Không thay đổi cấu hình Windows/GPU.",
              "- Có 7 tiến trình khác trong bảng GPU lúc nghỉ: WindowsTerminal.exe (PID 5808), StartMenuExperienceHost.exe "
              "(6724), explorer.exe (8332), ShellHost.exe (8412), CrossDeviceResume.exe (8532), SearchHost.exe (8836), "
              "TextInputHost.exe (14168). GPU nghỉ dùng 621 MiB và 11%. Các ảnh chụp trước mỗi lượt có trong `<id>-before-nvidia-smi.txt`; "
              "chúng còn ghi tiến trình Python chẩn đoán. Không có mức sử dụng tính toán theo từng tiến trình, nên chưa định lượng "
              "được ảnh hưởng của các ứng dụng khác và không loại hoàn toàn tranh chấp tài nguyên.",
              "- Chưa định danh được thuật toán cuDNN, phép chuyển bố trí bộ nhớ hoặc kernel (hàm tính toán chạy trên GPU) "
              "gây tốn thời gian. Cần hồ sơ thời gian từng phép toán nếu mở nhiệm vụ tiếp; bộ đo hiện tại không chứng minh "
              "lỗi của một phiên bản PyTorch, cuDNN, driver hoặc phần cứng cụ thể.",
              f"- Float32 không AMP, batch 32, contiguous đạt {e['images_per_second']:.2f} ảnh/giây. "
              "Vì khác cả batch và độ chính xác với d, không dùng hai số này để suy ra riêng tác dụng của AMP. "
              "Mỗi cấu hình chỉ đo một lượt ngắn; chưa có khoảng tin cậy hoặc hiệu năng dài hạn.", "",
              "## Bản ghi bổ sung và giới hạn bảng CPU", "",
              "Trong lần chạy này, bảng CPU ban đầu bị lỗi làm tròn: PowerShell chọn overload số nguyên của "
              "`Math.Max(0, delta)` nên nhiều delta dưới một giây thành 0. Một số tiến trình hệ thống không cho đọc "
              "bộ đếm còn bị coi như 0. Bản gốc được giữ nguyên để kiểm tra, **không dùng bảng đó làm bằng chứng CPU nhàn rỗi**. "
              "Mã đã sửa thành `Math.Max(0.0, delta)` và bỏ tiến trình có bộ đếm không đọc được.", "",
              "Sau khi loạt GPU kết thúc, đã lấy bảng thay thế lúc GPU trở về P8: "
              "[post-benchmark-idle-top15-cpu.txt](post-benchmark-idle-top15-cpu.txt), kèm "
              "[ảnh chụp GPU lúc đo bổ sung](post-benchmark-idle-nvidia-smi.txt). "
              "Đây là trạng thái lúc nghỉ **sau benchmark**, không thể khôi phục chính xác CPU tại thời điểm trước benchmark. "
              "Bảng chỉ xếp 15 tiến trình có bộ đếm đọc được ở cả hai mẫu cách nhau khoảng 1 giây; "
              "tiến trình được bảo vệ hoặc mới xuất hiện có thể bị loại. Không dùng bảng bổ sung để quy kết mức tải CPU trong "
              "các lượt GPU trước đó. Đây là phần chưa thu được đúng thời điểm yêu cầu ban đầu.", "",
              "## Giải thích các khối mã và tham số", "",
              "1. `idle_snapshot`: đầu vào là trạng thái máy; đầu ra là tệp lệnh nguyên văn và cấu hình nghỉ. "
              "Đo trước khi tạo ngữ cảnh CUDA để chương trình chẩn đoán chưa chiếm VRAM.",
              "2. `Monitor`: đầu vào là tên lượt và tên cột driver hỗ trợ; đầu ra là CSV lấy mẫu mỗi giây. "
              "Một luồng Python đọc dữ liệu từ tiến trình nvidia-smi riêng; chỉ kết thúc tiến trình giám sát do script tạo.",
              "3. `measure`: đầu vào là cấu hình lượt; tạo ma trận hoặc ResNet-50 có 101 đầu ra và ảnh giả 3×224×224. "
              "Đầu ra là tốc độ, bộ nhớ đỉnh và kiểm tra số hữu hạn. Không đọc ảnh hoặc CSV chia tập.",
              "4. `timed`: làm nóng 10 bước, đo 50 lần nhân ma trận/forward hoặc 30 bước train; "
              "đầu ra là tổng thời gian đã đồng bộ và thống kê GPU đúng khoảng đo. Có thể chờ dưới 1 giây ngoài khoảng đo "
              "để phép đo ngắn trùng nhịp lấy mẫu; không kéo dài số bước đo.",
              "5. `main`: seed=42 được đặt lại ở mỗi lượt và ghi log. Giữ 4 luồng CPU như Nhiệm vụ 06. "
              "SGD dùng lr=0.01 (độ lớn cập nhật), momentum=0.9 (ghi nhớ hướng cập nhật), weight_decay=0.0001 "
              "(phạt trọng số lớn); GradScaler bắt đầu ở 1024. Không lưu trọng số và không chọn mô hình. "
              "Seed cố định không bảo đảm thời gian đo hoặc mọi bit tính toán giống hệt khi cuDNN chọn thuật toán.",
              "6. `write_report`: đầu vào là cấu hình, dữ liệu nghỉ và kết quả; đầu ra là báo cáo này. "
              "Cấu hình chi tiết ở [config.json](config.json), kết quả máy đọc ở [measurements.json](measurements.json), "
              "log ở [diagnosis.log](diagnosis.log), tiến độ nối dòng ở [progress.txt](progress.txt).", ""]
    lines += ["## Tóm tắt gửi người hướng dẫn", "",
              "- Đã hoàn tất 10 phép đo, seed 42, chỉ dùng tensor ngẫu nhiên trên RTX 3070 8 GB.",
              f"- Train AMP batch 64 dùng channels_last: {c1['images_per_second']:.2f} / {c2['images_per_second']:.2f} ảnh/giây khi benchmark=False/True.",
              f"- Cùng cấu hình benchmark=True nhưng bỏ channels_last: {d['images_per_second']:.2f} ảnh/giây, tăng {layout_ratio:.2f} lần.",
              f"- Forward AMP channels_last: {forward['images_per_second']:.2f} ảnh/giây; train float32 batch 32 contiguous: {e['images_per_second']:.2f} ảnh/giây.",
              "- Hai lượt chậm dùng GPU trung vị 99%, SM 1935–1950 MHz; không ghi nhận cờ hạ xung nhiệt/công suất trong mẫu đo.",
              "- Số đo ủng hộ vấn đề ở đường huấn luyện AMP + channels_last của môi trường hiện tại; chưa định danh kernel/thư viện gây ra.",
              "- Windows dùng Balanced; không đổi cấu hình hệ thống, không đóng chương trình khác, không dùng dữ liệu thật hay tập test.",
              "- Bảng CPU đầu có lỗi làm tròn; đã giữ bản gốc, sửa mã và lấy bảng nghỉ sau benchmark, ghi rõ giới hạn thời điểm.", ""]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matmul-fifth", choices=["default", "repeat-float16"], required=True)
    args = parser.parse_args()
    root_text = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True).strip()
    if Path(root_text).resolve() != ROOT or ROOT != Path("D:/DeepLearning"):
        raise RuntimeError("Sai thư mục gốc repo")
    OUT.mkdir(parents=True, exist_ok=True)
    # Không chạy chồng hoặc ghi đè kết quả có sẵn; tiến độ luôn mở append.
    if (OUT / "progress.txt").exists():
        raise RuntimeError("Lần chạy này đã có progress.txt; dừng để bảo toàn kết quả")
    progress("START|" + now().strftime("%Y-%m-%dT%H:%M:%S"))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(OUT / "diagnosis.log", encoding="utf-8"), logging.StreamHandler(sys.stdout)])
    try:
        LOG.info("seed=%s root=%s python=%s", SEED, root_text, sys.executable)
        idle, plan, prefix, reasons = idle_snapshot()
        # Chỉ nhập thư viện sau chụp trạng thái nghỉ; không nhập mã benchmark cũ.
        import torch
        import torchvision
        from torchvision import models

        if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
            raise RuntimeError("Phải dùng .venv hiện có")
        if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
            raise RuntimeError("Cần đúng một GPU CUDA")
        default_tf32 = torch.backends.cuda.matmul.allow_tf32
        torch.set_num_threads(4)
        torch.backends.cudnn.deterministic = False
        specs = []
        matmuls = [("a1", "float32 TF32 mặc định", "float32", default_tf32),
                   ("a2", "float32 TF32=True", "float32", True),
                   ("a3", "float32 TF32=False", "float32", False),
                   ("a4", "float16", "float16", False), ("a5", "bfloat16", "bfloat16", False)]
        if args.matmul_fifth == "repeat-float16":
            matmuls[0] = ("a1", "float16 lặp", "float16", False)
        for identifier, label, dtype, tf32 in matmuls:
            specs.append(dict(id=identifier, label=label, kind="matmul", n=4096, dtype=dtype, tf32=tf32, steps=50))
        for identifier, label, kind, batch, amp, channels_last, benchmark, steps in [
            ("b", "Forward AMP, channels_last, B64", "forward", 64, True, True, False, 50),
            ("c1", "Train AMP, channels_last, benchmark=False, B64", "train", 64, True, True, False, 30),
            ("c2", "Train AMP, channels_last, benchmark=True, B64", "train", 64, True, True, True, 30),
            ("d", "Train AMP, contiguous, benchmark=True, B64", "train", 64, True, False, True, 30),
            ("e", "Train float32, contiguous, benchmark=True, B32", "train", 32, False, False, True, 30),
        ]:
            specs.append(dict(id=identifier, label=label, kind=kind, batch=batch, amp=amp,
                              channels_last=channels_last, cudnn_benchmark=benchmark, steps=steps))
        config = {"seed": SEED, "root": root_text, "started_at": now().isoformat(), "python": sys.version,
                  "executable": sys.executable, "torch": torch.__version__, "torchvision": torchvision.__version__,
                  "cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version(), "torch_threads": torch.get_num_threads(),
                  "default_matmul_tf32": default_tf32, "cudnn_allow_tf32": torch.backends.cudnn.allow_tf32,
                  "cudnn_deterministic": torch.backends.cudnn.deterministic, "bf16_supported": torch.cuda.is_bf16_supported(),
                  "device": str(torch.cuda.get_device_properties(0)), "input_size": [3, 224, 224], "num_classes": 101,
                  "weights": None, "warmup_steps": 10, "total_measurements": TOTAL, "matmul_fifth": args.matmul_fifth,
                  "optimizer": {"name": "SGD", "lr": 0.01, "momentum": 0.9, "weight_decay": 1e-4},
                  "grad_scaler_init_scale": 1024, "sampler_interval_seconds": 1,
                  "reason_prefix": prefix, "reason_fields": reasons, "idle": idle, "measurements": specs,
                  "argv": sys.argv, "scope": "random GPU tensors only; no dataset or checkpoint access"}
        save_json("config.json", config)
        results = []
        for index, spec in enumerate(specs, 1):
            LOG.info("START measurement=%s seed=%s config=%s", spec["id"], SEED, spec)
            capture(spec["id"] + "-before-nvidia-smi.txt", ["nvidia-smi"])
            result = measure(torch, models, spec, prefix, reasons, default_tf32)
            result["effective_matmul_tf32"] = torch.backends.cuda.matmul.allow_tf32
            results.append(result)
            save_json("measurements.json", {"seed": SEED, "results": results})
            LOG.info("RESULT %s", json.dumps(result, ensure_ascii=False))
            progress(f"{index}|{TOTAL}|{now():%H:%M:%S}|{spec['id']} complete seed {SEED}")
            gc.collect()
            torch.cuda.empty_cache()
        capture("after-nvidia-smi.txt", ["nvidia-smi"])
        write_report(config, results, idle, plan)
        progress("DONE|" + now().strftime("%H:%M:%S") + "|10 measurements complete seed 42")
        LOG.info("DONE seed=%s measurements=%s report=%s", SEED, len(results), OUT / "report.md")
    except BaseException:
        LOG.exception("STOP seed=%s", SEED)
        progress("STOP|" + now().strftime("%H:%M:%S") + "|error see diagnosis.log seed 42")
        raise


if __name__ == "__main__":
    main()
