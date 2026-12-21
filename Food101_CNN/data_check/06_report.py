import json
from time import perf_counter

from common import OUT, SEED, WORKERS, atomic, finish, parallel, results

SCRIPTS = ("01_image_stats.py", "02_outliers.py", "03_exact_duplicates.py",
           "04_near_duplicates.py", "05_class_balance.py", "06_report.py")


def load_step(job):
    # Job chứa bản chụp tệp kết quả, vì vậy thay đổi số liệu sẽ đổi checkpoint.
    step, content = job
    return step, json.loads(content)


if __name__ == "__main__":
    started = perf_counter()
    jobs = [(i, (OUT / f"step_{i:02}.json").read_text(encoding="utf-8")) for i in range(1, 6)]
    data = dict(results(parallel("06-report", jobs, load_step)))
    stats, outlier, exact, near, balance = (data[i] for i in range(1, 6))
    lines = [
        "# Kiểm chứng dữ liệu Food-101",
        "",
        f"Chạy trên laptop bằng Python CPU. Mỗi bước dùng {WORKERS} tiến trình con (4 nhân vật lý trừ 1). Seed lấy mẫu là {SEED}.",
        "",
        "## Lệnh chạy",
        "",
        "Từ gốc repo đã xác nhận bằng `git rev-parse --show-toplevel`, chạy các lệnh sau theo thứ tự.",
        "",
        "```powershell",
        *(f".venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/{script}" for script in SCRIPTS),
        "```",
        "",
        "Mỗi bước hiển thị tiến độ theo lô. Lô hoàn tất lưu trong `checkpoints/` và được dùng lại nếu đầu vào tương ứng giữ nguyên. Thời gian là thời gian thực của lượt chạy ghi kết quả, gồm đọc checkpoint nếu có.",
        "",
        "## 1. Định dạng và toàn vẹn",
        "",
        f"Quét {stats['images']:,} ảnh. Lỗi mở/giải mã: {stats['unreadable']:,}. Ảnh đọc được có số kênh khác 3: {stats['non_three_channel']:,}.",
        f"Độ sáng trung bình qua các ảnh: {stats['average_gray']:.2f}/255. Trung bình độ lệch chuẩn độ sáng từng ảnh: {stats['average_gray_std']:.2f}.",
        "Độ sáng là trung bình giá trị điểm ảnh sau khi chuyển xám. Độ tương phản ở đây là độ lệch chuẩn của các điểm ảnh xám trong từng ảnh. Kiểm tra giúp nhận diện ảnh lỗi và mô tả đầu vào.",
        "Ảnh nhỏ nhất theo số pixel:",
        "",
        *(f"- `{path}` ({w} × {h})" for path, w, h in stats["smallest"]),
        "",
        "Xem [thống kê từng ảnh](image_stats.csv), [ảnh lỗi](unreadable.csv), [20 ảnh nhỏ nhất](smallest_images.csv) và [ảnh khác 3 kênh](non_three_channel.csv).",
        "",
        "## 2. Ngoại lai theo lớp",
        "",
        "Tính phân vị độ sáng và tương phản trên ảnh đọc được trong từng lớp, gộp train và test cho kiểm kê dữ liệu. Ngưỡng dùng để đánh dấu các giá trị hiếm trong lớp cho người xem lại. Dùng bất đẳng thức nghiêm ngặt để xử lý các giá trị bằng ngưỡng.",
        "",
        "| Lý do | Lượt đánh dấu | Ảnh lấy mẫu |",
        "|---|---:|---:|",
        *(f"| {reason} | {count:,} | {outlier['samples'][reason]:,} |" for reason, count in outlier["counts"].items()),
        "",
        f"Có {outlier['unique_images']:,} ảnh khác nhau và {outlier['sheets']} bảng ảnh. Một ảnh có thể xuất hiện ở nhiều lý do. Mỗi lý do lấy 10% làm tròn lên, ngẫu nhiên không lặp, vào lưới 5 cột × 6 hàng trong `ngoai-lai/`.",
        "",
        "## 3. Trùng tệp",
        "",
        f"SHA-256 đọc byte của từng tệp để tìm các bản sao y hệt. Có {exact['groups']:,} nhóm, {exact['images']:,} ảnh, {exact['conflict_groups']:,} nhóm chứa nhãn khác nhau và {exact['errors']:,} lỗi đọc tệp khi băm.",
        f"Nhóm có trùng trong train: {exact['categories']['train_train']:,}. Trong test: {exact['categories']['test_test']:,}. Giữa hai tập: {exact['categories']['train_test']:,}. Một nhóm có thể thuộc nhiều loại.",
        "Xem [các nhóm trùng](duplicates_exact.csv) và [nhóm có nhãn mâu thuẫn](duplicates_exact_label_conflicts.csv).",
        "",
        "## 4. Ảnh gần trùng",
        "",
        f"Tạo pHash 64 bit cho {near['hashed']:,} ảnh, lỗi {near['errors']:,}. Khoảng cách Hamming là số bit khác nhau giữa hai mã. Chỉ mục bốn đoạn 16 bit tìm ứng viên, sau đó đếm số bit khác trên toàn mã. Nếu bỏ qua cả bốn đoạn, tổng khoảng cách của cặp ít nhất là 11. Mỗi cặp không thứ tự được đếm một lần.",
        "",
        "| Hamming | Train–train | Test–test | Train–test | Tập không rõ |",
        "|---:|---:|---:|---:|---:|",
        *(f"| {d} | {c['train_train']:,} | {c['test_test']:,} | {c['train_test']:,} | {c['unknown']:,} |"
          for d, c in near["counts"].items()),
        "",
        f"[Danh sách gần trùng](duplicates_near.csv) chứa {near['pairs_le8']:,} cặp có khoảng cách 0–8. Khoảng cách 9 và 10 chỉ đếm.",
        "Các bảng `gan-trung/` đặt hai ảnh của mỗi cặp cạnh nhau. Số cặp lấy mẫu theo khoảng cách: "
        + ", ".join(f"{d} → {n}" for d, n in near["samples"].items()) + ".",
        "Các cặp là ứng viên để xem lại bằng mắt. pHash bằng nhau có thể xảy ra với nội dung khác nhau, và ngưỡng 8 chỉ là phạm vi lưu danh sách theo yêu cầu.",
        "Khi hai mã có cùng số bit 1, khoảng cách Hamming luôn chẵn vì số bit đổi từ 1 sang 0 bằng số bit đổi từ 0 sang 1.",
        "",
        "## 5. Cân bằng lớp",
        "",
        f"`class_balance.csv` đối chiếu {balance['classes']} lớp, {balance['train']:,} ảnh train và {balance['test']:,} ảnh test. Có {balance['mismatched']} lớp lệch mốc 750/250 và {balance['unknown']} ảnh chưa rõ tập.",
        "",
        "## Thời gian từng bước",
        "",
        "| Bước | Giây |",
        "|---:|---:|",
        *(f"| {i} | {data[i]['seconds']:.3f} |" for i in range(1, 6)),
    ]
    finish(6, started)
    step6 = json.loads((OUT / "step_06.json").read_text(encoding="utf-8"))
    lines.extend([f"| 6 | {step6['seconds']:.3f} |", "",
                  "Các ảnh gốc được giữ nguyên. Chưa quyết định ngưỡng loại hay tách validation."])
    atomic(OUT / "report.md", lambda f: f.write("\n".join(lines) + "\n"))
    print(f"{stats['images']:,} ảnh, {stats['unreadable']} lỗi giải mã, {stats['non_three_channel']} ảnh khác 3 kênh.")
    print(f"{outlier['unique_images']:,} ảnh ngoại lai; {exact['groups']:,} nhóm trùng y hệt; {near['pairs_le8']:,} cặp pHash trong 0–8.")
    print(f"{balance['classes']} lớp; {balance['mismatched']} lớp lệch số lượng. Báo cáo: {OUT / 'report.md'}")

