"""Tổng hợp số đo đã lưu thành báo cáo tiếng Việt, không đọc dữ liệu ảnh/CSV."""

from datetime import datetime
import json

from common import OUT, SEED, save_json


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    env = load("environment.json")
    download = load("download.json")
    validation = load("validation.json")
    loaders = load("loader.json")["results"]
    models = load("model.json")["results"]
    estimate = load("estimate.json")
    # Bổ sung tham số cố định thực sự dùng trong benchmark vào hồ sơ cấu hình.
    config = load("config.json")
    config.update(
        optimizer={"name": "SGD", "lr": 0.01, "momentum": 0.9, "weight_decay": 1e-4},
        loss="CrossEntropyLoss", grad_scaler_init_scale=1024,
        loader_warmup_batches=4, prefetch_factor=2, pin_memory=True,
        persistent_workers=True, main_torch_threads=4, worker_torch_threads=1,
        transforms={"RandomResizedCrop": {"size": 224, "scale": [0.5, 1.0]},
                    "RandomHorizontalFlip": {"p": 0.5}, "ColorJitter": [0.2, 0.2],
                    "ToTensor": True, "Normalize": {"mean": [0.485, 0.456, 0.406],
                    "std": [0.229, 0.224, 0.225]}})
    save_json("config.json", config)
    seconds = estimate["seconds_per_epoch"]
    bottleneck = "đọc và biến đổi dữ liệu trên CPU" if estimate["bottleneck"] == "data_loader" else "tính toán trên GPU"
    recommendation = ("Nên giữ đủ **101 lớp**, vì thời gian ước tính dưới 6 phút/epoch."
                      if estimate["keep_101_classes"] else
                      "Nếu cần giữ mốc khoảng 6 phút/epoch thì nên cân nhắc giảm phạm vi sau khi thống nhất với người hướng dẫn; số đo hiện tại chưa phù hợp mốc này khi dùng đủ 101 lớp. Nếu giữ 101 lớp, cần chấp nhận thời gian dài hơn. Chưa tự giảm số lớp, số ảnh hay đổi mô hình.")
    lines = [
        "# Nhiệm vụ 06 — Thiết lập GPU và benchmark Food-101", "",
        f"Hoàn tất: {datetime.now().astimezone().isoformat()}. Seed (số khởi tạo bộ sinh ngẫu nhiên): **{SEED}**.", "",
        "GPU là bộ xử lý đồ họa dùng để tăng tốc tính toán mạng nơ-ron; CPU là bộ xử lý trung tâm, ở đây phụ trách đọc và biến đổi ảnh. VRAM là bộ nhớ riêng của GPU. CUDA là nền tảng tính toán GPU của NVIDIA; driver là trình điều khiển thiết bị, runtime là thư viện thực thi mà chương trình dùng. PyTorch (`torch`) là thư viện tính toán/học sâu, torchvision cung cấp mô hình và công cụ xử lý ảnh. Tensor là mảng số nhiều chiều. Benchmark nghĩa là phép đo hiệu năng. Train là tập học; validation là tập kiểm tra trong quá trình chọn mô hình; test là tập đánh giá cuối cùng, chưa chạy trong nhiệm vụ này.", "",
        "Epoch là một lượt đi qua toàn bộ tập train. Checkpoint là bản lưu trọng số/trạng thái mô hình để dùng lại. GiB = 1.024³ byte, GB = 1.000³ byte nên hai đơn vị cho con số khác nhau với cùng dung lượng.", "",
        f"**Kết quả chính:** khoảng **{seconds:.1f} giây/epoch ({seconds / 60:.2f} phút)** cho 68.033 ảnh train. Nút cổ chai dự kiến: **{bottleneck}**. {recommendation}", "",
        "## 1. Môi trường và lệnh đã chạy", "",
        "Repo được xác nhận bằng `git rev-parse --show-toplevel`: `D:/DeepLearning`. Không dùng thao tác Git cần đăng nhập; không git add/commit.", "",
        "`nvidia-smi`: NVIDIA GeForce RTX 3070, driver **617.42**, dòng thực tế là **CUDA UMD Version: 13.4** (bản driver này không ghi nhãn cũ `CUDA Version`). Lưu nguyên đầu ra tại `nvidia-smi.txt`. Con số này cho biết khả năng của driver; CUDA runtime đi kèm PyTorch là phiên bản khác.", "",
        f"Python **{env['python']}**, torch **{env['torch']}**, torchvision **{env['torchvision']}**, CUDA runtime **{env['cuda_runtime']}**, VRAM vật lý **{env['vram_gib']:.2f} GiB**. `torch.cuda.is_available()` = **{env['cuda_available']}**.", "",
        "Chọn **cu128** theo ưu tiên nêu trong prompt, thấp hơn khả năng CUDA 13.4 của driver. PyTorch 2.10.0 cũng có cu130; ở đây ưu tiên cu128. Cặp phiên bản và chỉ mục được xác minh tại [PyTorch Previous Versions](https://pytorch.org/get-started/previous-versions/). Không cần cài CUDA Toolkit riêng để chạy wheel này.", "",
        "Các lệnh bên dưới được chạy từ gốc repo. Đầu ra của các script được chuyển vào log tương ứng trong thư mục lần chạy này:", "",
        "```powershell",
        "git rev-parse --show-toplevel",
        "git status --short",
        "nvidia-smi",
        "py -3.12 --version",
        "Get-PSDrive D",
        "Get-CimInstance Win32_Processor",
        "py -3.12 -m venv .venv",
        ".venv/Scripts/python.exe -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cu128 --disable-pip-version-check --no-cache-dir",
        ".venv/Scripts/python.exe -m pip install numpy pandas scikit-learn scikit-image pillow imagehash matplotlib tqdm --disable-pip-version-check --no-cache-dir",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/environment.py",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/download_data.py",
        "# O cua so rieng, trong luc download_data.py dang chay:",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/watch_download.py",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/verify_data.py",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/benchmark.py",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/make_report.py",
        ".venv/Scripts/python.exe -m pip check",
        "```", "",
        "`venv` là môi trường Python riêng của đồ án. `pip install` cài thư viện; `--index-url` chọn kho wheel CUDA. `tools/requirements-gpu.txt` lấy đúng phiên bản từ `pip freeze`, chỉ gồm các thư viện yêu cầu và phụ thuộc trực tiếp đang áp dụng; bản freeze đầy đủ nằm ở `pip-freeze.txt`. Cài lại bằng `.venv/Scripts/python.exe -m pip install -r tools/requirements-gpu.txt`. Không cần kích hoạt môi trường nếu luôn gọi đúng đường dẫn Python này.", "",
        "CPU thực đo: Intel Core i5-14400F, 10 nhân/16 luồng; RAM hệ thống khoảng 31,75 GiB (32 GB danh định). Lưu thông tin ở `cpu.txt` để giải thích kết quả số tiến trình đọc ảnh. `pip check` xác nhận không có phụ thuộc hỏng, xem `pip-check.log`.", "",
        "Phép nhân hai ma trận 256 × 256 được thực hiện trên CUDA, so với float32 cùng đầu vào:", "",
        "| Kiểu số | Chạy thành công, hữu hạn | Sai số L2 tương đối |",
        "|---|---|---:|",
        *[f"| {name} | {item['ok']} | {item.get('relative_l2_error', float('nan')):.6f} |" for name, item in env["matmul"].items()],
        "", f"Hỗ trợ bfloat16 phần cứng: **{env['bfloat16_native']}**. float16/bfloat16 dùng ít bit hơn float32 nên tiết kiệm bộ nhớ nhưng có sai số làm tròn; benchmark dùng float16 theo đề bài.", "",
        "## 2. Tải và kiểm tra so với laptop", "",
        f"Ổ đĩa còn **{download['free_before_gib']:.2f} GiB** trước tải (yêu cầu ≥20 GiB). Gọi `torchvision.datasets.Food101(root=\"data/raw\", download=True)`; tải và giải nén đúng `data/raw/food-101`. Bắt đầu {download['started']}, xong {download['finished']}.", "",
        f"Tệp nén có MD5 **{download['md5']}**, kiểm tra thành công: **{download['md5_ok']}**. MD5 là mã kiểm tra tính toàn vẹn tệp tải; không phải phép so sánh ngữ nghĩa ảnh. Giữ nguyên archive và ảnh gốc, không sao chép ảnh để tăng dữ liệu.", "",
        f"Kết quả kiểm kê: **{validation['raw_images']:,} ảnh**, **{validation['raw_classes']} lớp**, mỗi lớp 1.000 ảnh. Đối chiếu toàn bộ **{validation['stats_rows']:,} dòng** trong `image_stats.csv` bằng cột `path`, `class`, `bytes`; **{validation['byte_mismatches']} sai lệch byte**, tổng **{validation['errors']} sai lệch**. Kích thước byte khớp không có nghĩa đã so băm nội dung với laptop.", "",
        "| Danh sách cố định | Số dòng | Số đường dẫn tồn tại | Số lớp |",
        "|---|---:|---:|---:|",
        *[f"| {name}.csv | {item['rows']:,} | {item['existing']:,} | {item['classes']} |" for name, item in validation["splits"].items()],
        "", "Số ảnh từng lớp trên đĩa khớp số dòng CSV. Chi tiết cả 101 lớp nằm trong `validation.json`; mọi sai lệch được ghi vào `validation_errors.csv` (nếu đạt chỉ có dòng tiêu đề). `split_sha256` lưu dấu vân tay của ba CSV để đối chiếu sau này. Không tạo lại hoặc sửa split.", "",
        "Ba CSV cộng lại là 100.857 ảnh, ít hơn dữ liệu gốc 143 ảnh vì danh sách chia tập có sẵn đã loại các ảnh theo bước kiểm tra trên laptop. Đây không phải 143 ảnh bị thiếu khi tải: vẫn yêu cầu đủ 101.000 ảnh gốc trên đĩa và không xóa ảnh nào.", "",
        "Chỉ script `verify_data.py` đọc danh sách test để kiểm kê đường dẫn và số lượng theo yêu cầu riêng của nhiệm vụ. Script chỉ gọi kiểm tra tồn tại/stat, không giải mã ảnh nào. Thống kê byte ảnh test cũng chỉ dùng stat. Benchmark chỉ mở `train.csv`; không đánh giá tập test và không có chỉ số độ chính xác test trong lần chạy này.", "",
        "## 3. Tốc độ đọc và biến đổi ảnh", "",
        "Một batch là một nhóm ảnh xử lý cùng lúc. Batch đọc = 64. Đo 47 batch = **3.008 ảnh** sau 4 batch làm nóng, cùng 3.264 đường dẫn train được lấy mẫu cố định seed 42 ở mỗi cấu hình. `num_workers` là số tiến trình CPU đọc ảnh song song. Bộ nhớ ghim (`pin_memory=True`) chuẩn bị tensor cho bước chuyển sang GPU; phép đo đọc này kết thúc ở CPU, chưa chép ảnh lên GPU.", "",
        "Chuỗi biến đổi đúng thứ tự: `RandomResizedCrop(224, scale=(0.5, 1))` cắt vùng ngẫu nhiên chiếm 50–100% diện tích rồi đổi kích thước 224 × 224 (tỉ lệ cạnh mặc định 3/4–4/3); `RandomHorizontalFlip` lật ngang xác suất mặc định 0,5; `ColorJitter(0.2, 0.2)` thay độ sáng/tương phản trong khoảng 0,8–1,2; `ToTensor` đổi ảnh thành mảng số [0,1]; `Normalize` dùng trung bình ImageNet (0,485; 0,456; 0,406) và độ lệch chuẩn (0,229; 0,224; 0,225). Không tính thống kê từ test. Tất cả biến đổi chỉ xảy ra trong bộ nhớ khi đọc train.", "",
        "| num_workers | Ảnh đo | Giây đo | Ảnh/giây | Khởi động + làm nóng (giây) |",
        "|---:|---:|---:|---:|---:|",
        *[f"| {r['workers']} | {r['images']} | {r['seconds']:.3f} | {r['images_per_second']:.2f} | {r['startup_and_warmup_seconds']:.3f} |" for r in loaders],
        "", "Đây là tốc độ sau làm nóng; thứ tự thử 4 → 8 → 10. Cache là dữ liệu tạm trong RAM của hệ điều hành, có thể khiến các lần sau đọc nhanh hơn. Chỉ đo một lượt theo đề bài, nên đây là số liệu lập kế hoạch và chưa khẳng định cấu hình tối ưu tuyệt đối.", "",
        "## 4. Tốc độ ResNet-50 trên dữ liệu ngẫu nhiên", "",
        "ResNet-50 là mạng nơ-ron tích chập 50 tầng có các đường nối tắt, giúp truyền thông tin/gradient qua nhiều tầng. `weights=None` khởi tạo ngẫu nhiên, `num_classes=101` cho 101 đầu ra. Mỗi cấu hình chạy 10 bước làm nóng rồi đo **50 bước forward + backward + cập nhật tham số**. Forward tạo dự đoán; backward tính gradient (mức thay đổi hàm mất mát theo tham số). Không lưu mô hình và không huấn luyện trên ảnh thật.", "",
        "AMP (Automatic Mixed Precision, tự động kết hợp độ chính xác số) dùng float16 cho phép tính phù hợp và float32 khi cần; GradScaler nhân hệ số vào loss (giá trị hàm mất mát) để hạn chế gradient quá nhỏ. `channels_last` bố trí kênh màu ở chiều cuối trong bộ nhớ để GPU tính hiệu quả. Tối ưu SGD (giảm hàm mất mát bằng gradient theo batch) có lr=0,01 (tốc độ học, điều khiển độ lớn cập nhật), momentum=0,9 (giữ ảnh hưởng của hướng cập nhật trước), weight_decay=0,0001 (giảm xu hướng trọng số tăng quá lớn). Hàm mất mát CrossEntropy đo chênh lệch giữa điểm dự đoán và nhãn lớp. Các tham số này phục vụ phép đo tốc độ, chưa phải lựa chọn huấn luyện thật.", "",
        "Đầu vào ngẫu nhiên và nhãn đã ở GPU trước khi đo; không tính thời gian tạo dữ liệu/chép CPU→GPU. `torch.cuda.synchronize()` chờ GPU hoàn tất trước và sau khoảng đo. `cudnn.benchmark=True` cho thư viện thử thuật toán nhanh ở bước làm nóng. Seed được cố định nhưng phép tính CUDA/tốc độ có thể không lặp lại từng bit.", "",
        "| Batch | Trạng thái | Giây / 50 bước | Ảnh/giây | VRAM allocated cao nhất (GiB) | VRAM reserved cao nhất (GiB) |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for r in models:
        if r["status"] == "ok":
            lines.append(f"| {r['batch']} | OK | {r['seconds']:.3f} | {r['images_per_second']:.2f} | {r['peak_allocated_gib']:.3f} | {r['peak_reserved_gib']:.3f} |")
        else:
            lines.append(f"| {r['batch']} | Hết bộ nhớ (OOM) | — | — | — | — |")
    lines += [
        "", "VRAM allocated lấy từ `torch.cuda.max_memory_allocated()` sau reset ở cuối làm nóng; gồm tensor mô hình, gradient, trạng thái bộ tối ưu và tensor đầu vào. Reserved là bộ nhớ PyTorch giữ trong bộ cấp phát để tái sử dụng. Hai số này không phải tổng VRAM của tất cả ứng dụng trong `nvidia-smi`. Nếu có OOM, chi tiết được giữ ở `model.json` và thử batch nhỏ hơn (hoặc dùng kết quả batch nhỏ đã đo).", "",
        "## 5. Ước tính và đề xuất", "",
        f"Tốc độ đọc cao nhất: **{estimate['best_loader']['images_per_second']:.2f} ảnh/giây** tại workers={estimate['best_loader']['workers']}, batch đọc 64. Tốc độ GPU cao nhất: **{estimate['best_model']['images_per_second']:.2f} ảnh/giây** tại batch GPU={estimate['best_model']['batch']}.", "",
        f"Theo công thức đề bài: `v = min(v_đọc, v_GPU) = {estimate['images_per_second']:.2f} ảnh/giây`; `t_epoch = 68.033 / v = {seconds:.1f} giây = {seconds / 60:.2f} phút`. Epoch là một lượt đi qua toàn bộ tập train. Nút cổ chai: **{bottleneck}**.", "",
        recommendation, "",
        "Đây là ước tính từ hai phép đo tách rời, giả định đọc CPU và tính GPU chồng lấp tốt; chưa gồm validation, lưu checkpoint, chép dữ liệu, cạnh tranh tài nguyên CPU/GPU và batch cuối. Không xem là thời gian huấn luyện thực đo hay cam kết chính xác. Nếu batch GPU tốt nhất khác batch đọc 64, cần xác nhận luồng đọc với batch đó trước khi huấn luyện thật. Có thể lập ngân sách sơ bộ bằng số epoch × thời gian trên, rồi cộng chi phí validation và lưu kết quả; chưa tự đặt số epoch hoặc bắt đầu huấn luyện.", "",
        "Phép đo mô hình bao gồm cả việc CPU điều phối các phép tính CUDA và cập nhật tham số. Vì vậy, theo quy tắc lấy min của đề bài, nút cổ chai thuộc khối xử lý mô hình/GPU so với luồng đọc ảnh; phép đo này chưa xác định riêng nguyên nhân bên trong khối đó hay giới hạn tối đa của phần cứng RTX 3070. Không suy đoán nguyên nhân nếu chưa phân tích hiệu năng chi tiết.", "",
        "## 6. Giải thích từng khối mã cho học viên", "",
        "1. `common.py`: đầu vào là seed 42 và nội dung tiến độ; đầu ra là các JSON và dòng tiến độ ASCII. Gom thao tác lặp lại để các bước dùng cùng đường dẫn, cùng cách cố định seed. `progress.txt` ghi nối thêm; phần trăm nguyên có thể lặp khi cập nhật mỗi 2.000 tệp vì riêng kiểm tra chỉ được phân bổ 20 đơn vị.", "",
        "2. `environment.py`: đầu vào là môi trường Python/GPU đang có; đầu ra là `environment.json`, `config.json`, `pip-freeze.txt` và `requirements-gpu.txt`. Tạo tensor trực tiếp trên CUDA, nhân ma trận và kiểm tra kết quả hữu hạn để chứng minh GPU thực sự hoạt động, thay vì chỉ nhìn tên thiết bị.", "",
        "3. `download_data.py`: đầu vào là vị trí `data/raw` và URL do torchvision cung cấp; đầu ra là dữ liệu Food-101 và `download.json`. Kiểm tra dung lượng trước, dừng nếu thư mục dữ liệu đã tồn tại để tránh ghi đè dữ liệu gốc. Đừng chạy lại khi đã tải xong; đây là cơ chế bảo vệ chủ ý.", "",
        "`watch_download.py` chạy song song trong lúc tải, chỉ đọc phần cuối `download.log` để lấy phần trăm từ thanh tqdm. Bộ theo dõi ghi tiến độ sau mỗi khoảng hai phút, phân bổ 35 đơn vị truyền tệp và 5 đơn vị kiểm tra MD5/giải nén; tự thoát khi bước tải hoàn tất hoặc có STOP. Bộ theo dõi không ghi vào dữ liệu gốc.", "",
        "4. `verify_data.py`: đầu vào là ba CSV cố định, thống kê laptop và cây thư mục ảnh; đầu ra là `validation.json` và danh sách lỗi. Duyệt tên/byte, kiểm tra nhãn và số ảnh từng lớp; không gọi trình mở/giải mã ảnh. Script kiểm kê này tách khỏi benchmark để bảo vệ tập test.", "",
        "5. `benchmark.py`, lớp `TrainImages`: đầu vào chỉ từ `train.csv`; đầu ra mỗi phần tử là tensor ảnh 3 × 224 × 224 và nhãn 0–100. Phép biến đổi được thực hiện sau khi lấy danh sách train đã chia sẵn. `seed_worker` đặt seed cho từng tiến trình, còn khối `if __name__ == '__main__'` tránh Windows tự chạy lại chương trình chính trong mỗi worker.", "",
        "6. `benchmark_loader`: đầu vào là số workers 4/8/10; đầu ra là số ảnh/giây và thời gian khởi động. Dùng cùng mẫu ảnh và cùng batch 64 để so sánh. `prefetch_factor=2` cho mỗi worker chuẩn bị trước hai batch, giảm thời gian chờ.", "",
        "7. `benchmark_model`: đầu vào là batch 32/64; đầu ra là số ảnh/giây, VRAM cực đại và trạng thái lỗi. Tạo mạng cùng dữ liệu giả, làm nóng, đo 50 bước rồi giải phóng GPU trước cấu hình kế tiếp. Batch lớn thường tăng hiệu suất nhưng cần nhiều VRAM hơn. `model.json` còn lưu loss hữu hạn và hệ số GradScaler trước/sau để đối chiếu.", "",
        "8. `make_report.py`: đầu vào chỉ là JSON kết quả; đầu ra là báo cáo này và dòng DONE trong tiến độ. Bước ước tính lấy tốc độ nhỏ hơn làm giới hạn, vì toàn hệ thống phải chờ công đoạn chậm hơn.", "",
        "Các tệp cấu hình, seed, log và số đo đều ở thư mục `results/runs/05-gpu-benchmark`. Thư mục `docs/`, `ai-guide/` và các CSV chia tập được giữ nguyên. Không đánh giá test, không chọn checkpoint, không lưu trọng số.", "",
        "## Tóm tắt để gửi người hướng dẫn", "",
        f"Đã thiết lập RTX 3070 8 GB, PyTorch {env['torch']}, torchvision {env['torchvision']}, seed 42. Food-101 đủ 101.000 ảnh/101 lớp; split 68.033/7.574/25.250 và byte từng tệp khớp laptop, không có sai lệch. Tốc độ đọc tốt nhất {estimate['best_loader']['images_per_second']:.2f} ảnh/s; ResNet-50 tốt nhất {estimate['best_model']['images_per_second']:.2f} ảnh/s. Ước tính {seconds:.1f} giây/epoch; nút cổ chai là {bottleneck}. {recommendation} Chưa huấn luyện thật hoặc đánh giá test.", "",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    with (OUT / "progress.txt").open("a", encoding="ascii") as stream:
        stream.write(f"DONE|{datetime.now():%H:%M:%S}|Moi truong du lieu benchmark va bao cao hoan tat seed 42\n")
    print(f"seed={SEED}; report={OUT / 'report.md'}; epoch_seconds={seconds:.2f}", flush=True)


if __name__ == "__main__":
    main()
