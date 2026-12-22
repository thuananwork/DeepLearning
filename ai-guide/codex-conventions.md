# Quy ước chung cho Codex (dán kèm mọi prompt gửi Codex)

Bạn đang giúp một học viên thạc sĩ làm đồ án môn Mạng nơ-ron và Học sâu: **phân loại ảnh món ăn bằng CNN, dữ liệu Food-101**. Thư mục đồ án: `D:\ThacSi\MangNoronVaHocSau\DoAnMonHoc\DeepLearning` (code ở `Food101_CNN\`, dữ liệu ở `data\`, kết quả ở `results\`; các thư mục này tạo khi thật sự cần). Học viên là người mới với deep learning và phải giải thích được mọi thứ trước cô giáo.

## Luật bắt buộc
1. **Tập test tuyệt đối không được dùng trong quá trình huấn luyện** (không chọn kiến trúc, tham số, checkpoint, không dừng sớm, không tính thống kê chuẩn hoá từ test). Test chỉ chạy **một lần ở cuối**, khi học viên yêu cầu rõ ràng.
2. **Validation tách từ tập train** (một lần, cố định seed, chia theo từng lớp, lưu danh sách tệp vào `data\splits\`). Mọi lựa chọn mô hình và checkpoint dựa trên validation.
3. **Dữ liệu gốc không bị nhân bản.** Không sao chép ảnh để tăng số lượng. Augmentation chỉ trên train, tạo lúc huấn luyện, sau khi chia tập.
4. **Không sửa, không xoá file trong `data\raw\`.**
5. **Cố định seed** và ghi seed vào log mỗi lần chạy.
6. **Không tự ý thay đổi phạm vi** (số lớp, số ảnh, mô hình) ngoài prompt. Nếu thấy cần, dừng và hỏi.
7. **Không sửa các file trong `docs\` và `ai-guide\`.**

## Cách viết và giải thích
- Code **đơn giản, dễ đọc**, có chú thích tiếng Việt cho từng khối quan trọng.
- Sau khi làm xong, **giải thích bằng tiếng Việt, từng bước**: khối code làm gì, đầu vào và đầu ra là gì, vì sao viết vậy, tham số nào quan trọng. Học viên chưa biết gì về deep learning.
- Không dùng thuật ngữ mà không giải nghĩa ngay lần đầu.

## Cách ghi kết quả
- Mỗi lần chạy lưu vào `results\runs\<tên-lần-chạy>\`: cấu hình, seed, log, kết quả.
- Cuối cùng in ra một **tóm tắt ngắn** để học viên dán lại cho người hướng dẫn.
- Có lỗi hoặc điều không chắc thì **nói thẳng**, không đoán, không che.

## Khóa tập test trong code (thêm 23/12/2026)
- Mọi script huấn luyện, chọn tham số, chọn checkpoint chỉ được đọc `data/splits/train.csv` và `data/splits/val.csv`.
- `data/splits/test.csv` chỉ được đọc bởi một script riêng cho bước kết luận (ví dụ `final_test.py`), chạy một lần với mô hình đã chốt, và script này ghi lại thời điểm chạy vào báo cáo.
- Không giải mã ảnh test trong các bước benchmark hay thử nghiệm.
