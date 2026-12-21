# Kiểm chứng dữ liệu Food-101

Chạy trên laptop bằng Python CPU. Mỗi bước dùng 3 tiến trình con (4 nhân vật lý trừ 1). Seed lấy mẫu là 42.

## Lệnh chạy

Từ gốc repo đã xác nhận bằng `git rev-parse --show-toplevel`, chạy các lệnh sau theo thứ tự.

```powershell
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/01_image_stats.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/02_outliers.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/03_exact_duplicates.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/04_near_duplicates.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/05_class_balance.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/06_report.py
```

Mỗi bước hiển thị tiến độ theo lô. Lô hoàn tất lưu trong `checkpoints/` và được dùng lại nếu đầu vào tương ứng giữ nguyên. Thời gian là thời gian thực của lượt chạy ghi kết quả, gồm đọc checkpoint nếu có.

## 1. Định dạng và toàn vẹn

Quét 101,000 ảnh. Lỗi mở/giải mã: 0. Ảnh đọc được có số kênh khác 3: 3.
Độ sáng trung bình qua các ảnh: 118.13/255. Trung bình độ lệch chuẩn độ sáng từng ảnh: 59.46.
Độ sáng là trung bình giá trị điểm ảnh sau khi chuyển xám. Độ tương phản ở đây là độ lệch chuẩn của các điểm ảnh xám trong từng ảnh. Kiểm tra giúp nhận diện ảnh lỗi và mô tả đầu vào.
Ảnh nhỏ nhất theo số pixel:

- `data/raw/food-101/images/macarons/3247436.jpg` (512 × 122)
- `data/raw/food-101/images/chicken_wings/1009927.jpg` (512 × 140)
- `data/raw/food-101/images/pad_thai/753725.jpg` (512 × 165)

Xem [thống kê từng ảnh](image_stats.csv), [ảnh lỗi](unreadable.csv), [20 ảnh nhỏ nhất](smallest_images.csv) và [ảnh khác 3 kênh](non_three_channel.csv).

## 2. Ngoại lai theo lớp

Tính phân vị độ sáng và tương phản trên ảnh đọc được trong từng lớp, gộp train và test cho kiểm kê dữ liệu. Ngưỡng dùng để đánh dấu các giá trị hiếm trong lớp cho người xem lại. Dùng bất đẳng thức nghiêm ngặt để xử lý các giá trị bằng ngưỡng.

| Lý do | Lượt đánh dấu | Ảnh lấy mẫu |
|---|---:|---:|
| qua-toi | 1,010 | 101 |
| qua-sang | 1,010 | 101 |
| tuong-phan-thap | 1,010 | 101 |

Có 2,638 ảnh khác nhau và 12 bảng ảnh. Một ảnh có thể xuất hiện ở nhiều lý do. Mỗi lý do lấy 10% làm tròn lên, ngẫu nhiên không lặp, vào lưới 5 cột × 6 hàng trong `ngoai-lai/`.

## 3. Trùng tệp

SHA-256 đọc byte của từng tệp để tìm các bản sao y hệt. Có 8 nhóm, 16 ảnh, 2 nhóm chứa nhãn khác nhau và 0 lỗi đọc tệp khi băm.
Nhóm có trùng trong train: 6. Trong test: 0. Giữa hai tập: 2. Một nhóm có thể thuộc nhiều loại.
Xem [các nhóm trùng](duplicates_exact.csv) và [nhóm có nhãn mâu thuẫn](duplicates_exact_label_conflicts.csv).

## 4. Ảnh gần trùng

Tạo pHash 64 bit cho 101,000 ảnh, lỗi 0. Khoảng cách Hamming là số bit khác nhau giữa hai mã. Chỉ mục bốn đoạn 16 bit tìm ứng viên, sau đó đếm số bit khác trên toàn mã. Nếu bỏ qua cả bốn đoạn, tổng khoảng cách của cặp ít nhất là 11. Mỗi cặp không thứ tự được đếm một lần.

| Hamming | Train–train | Test–test | Train–test | Tập không rõ |
|---:|---:|---:|---:|---:|
| 0 | 68 | 4 | 36 | 0 |
| 1 | 0 | 0 | 0 | 0 |
| 2 | 13 | 2 | 6 | 0 |
| 3 | 0 | 0 | 0 | 0 |
| 4 | 10 | 0 | 6 | 0 |
| 5 | 0 | 0 | 0 | 0 |
| 6 | 16 | 1 | 13 | 0 |
| 7 | 0 | 0 | 0 | 0 |
| 8 | 178 | 21 | 124 | 0 |
| 9 | 0 | 0 | 0 | 0 |
| 10 | 2,022 | 233 | 1,353 | 0 |

[Danh sách gần trùng](duplicates_near.csv) chứa 498 cặp có khoảng cách 0–8. Khoảng cách 9 và 10 chỉ đếm.
Các bảng `gan-trung/` đặt hai ảnh của mỗi cặp cạnh nhau. Số cặp lấy mẫu theo khoảng cách: 0 → 20, 2 → 20, 4 → 16, 6 → 20, 8 → 20.
Các cặp là ứng viên để xem lại bằng mắt. pHash bằng nhau có thể xảy ra với nội dung khác nhau, và ngưỡng 8 chỉ là phạm vi lưu danh sách theo yêu cầu.
Kiểm tra lại mã trong checkpoint cho thấy cả 101.000 mã có đúng 32 bit 1. Vì mỗi bit đổi từ 1 sang 0 có một bit đổi từ 0 sang 1 tương ứng, các khoảng cách lẻ đều có 0 cặp.

## 5. Cân bằng lớp

`class_balance.csv` đối chiếu 101 lớp, 75,750 ảnh train và 25,250 ảnh test. Có 0 lớp lệch mốc 750/250 và 0 ảnh chưa rõ tập.

## Thời gian từng bước

| Bước | Giây |
|---:|---:|
| 1 | 736.130 |
| 2 | 6.016 |
| 3 | 1244.023 |
| 4 | 467.410 |
| 5 | 2.201 |
| 6 | 0.563 |

Các ảnh gốc được giữ nguyên. Chưa quyết định ngưỡng loại hay tách validation.
