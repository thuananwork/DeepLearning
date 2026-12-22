# Danh sách câu hỏi tổng hợp để hỏi cô (hỏi một lần)

Cập nhật 14/12/2026. Gạch bỏ câu nào đã có câu trả lời và ghi câu trả lời bên cạnh.

1. Food-101 có bị coi là bộ quá nổi tiếng không? Nếu có, nhóm nên bổ sung gì (ví dụ một tập nhỏ tự chụp để kiểm tra thêm)?
   - Trả lời (14/12): không vấn đề. Máy đủ mạnh thì chạy cả tập, không thì cắt một phần từ tập này.
2. Ảnh Food-101 thuộc người dùng Foodspotting, giấy phép chỉ cho dùng khoa học hợp lý. Như vậy có đáp ứng "bản quyền cho phép toàn bộ tập" không?
   - Trả lời: không đáp ứng "toàn bộ tập", nhưng được phép dùng một phần hoặc toàn bộ trong đồ án thạc sĩ này.
3. Nếu so với kết quả công bố của nghiên cứu khác thay vì tự chạy baseline, có cần chạy lại cùng điều kiện (cùng chia tập, cùng độ phân giải) không?
   - Trả lời: cô giao nhóm đề xuất. Đề xuất: so sánh chính với baseline tự chạy cùng điều kiện, số công bố chỉ để tham khảo (xem `topic-food101.md` mục 9.3).
4. Mô hình nặng chạy lâu: có được giảm số lớp hoặc số ảnh vì giới hạn tài nguyên không? Cần tối thiểu mấy seed?
   - Trả lời: được giảm. Đề xuất giảm số lớp (101, 30 hoặc 20) và seed theo mức độ dao động (xem `topic-food101.md` mục 9.2, 9.4).
5. Phần ViT và demo web có cần thiết không, hay chỉ cần phần lõi?
   - Trả lời: có cần thiết nhưng không cần quá để tâm.
6. Dùng AI: PDF cho phép nếu khai báo, lời cô nói là không dùng AI để viết báo cáo. Hỗ trợ giải thích và hướng dẫn code có được không, phần nào bắt buộc tự viết?
   - Trả lời: tự viết hết báo cáo nhưng được hỗ trợ.
7. File Word nộp cùng slide trên Classroom (trước 10/01) là báo cáo đầy đủ hay bản tóm tắt?
   - Trả lời: là bản báo cáo đầy đủ, An tự viết, Claude chỉ đưa dàn ý và hướng dẫn (xem `report-outline.md`).
8. Ngày thuyết trình trước lớp là khi nào?
   - Trả lời: 17/01/2027.
9. Cô nói chọn checkpoint tốt nhất theo một độ đo trên validation "nếu có thể ưu tiên" một loại nào đó (An ghi chưa chắc là "best val loss" hay một độ đo khác): chính xác cô muốn ưu tiên độ đo nào?
   - Trả lời (An nói 20/12): cần dùng **nhiều độ đo**, một độ đo chính và vài độ đo phụ, phù hợp bài phân loại ảnh. Chưa nhớ cô chỉ đích danh độ đo nào. **An chốt 20/12: dùng đề xuất của Claude**, không cần hỏi cô nữa trừ khi cô chỉ định khác. Đề xuất: chọn checkpoint theo **validation loss** (cố định từ trước, hoà thì xét top-1 accuracy); báo cáo top-1, top-5, macro F1 làm độ đo chính; confusion matrix, precision/recall/F1 từng lớp, thời gian và kích thước mô hình làm độ đo phụ.
10. Cô nhắc ví dụ "BatchNorm và validation": ý cô là so sánh có và không có BatchNorm trên tập validation, hay còn ý nào khác?
   - Trả lời (An nói): ý cô là so sánh có và không có BatchNorm, chứng minh trên tập validation.
11. (20/12) Cô nói cần kiểm tra dữ liệu **nằm ngoài các lớp đã train** và loại dữ liệu khác với các lớp đó. Ý cô là (a) làm sạch tập dữ liệu: loại ảnh không phải món ăn hoặc không thuộc lớp nào trong 101 lớp, hay (b) xử lý ảnh lạ khi dùng mô hình (demo, dự đoán): trả "không chắc chắn / ngoài các lớp" thay vì ép vào một trong 101 lớp? Với tập test của Food-101 đã được duyệt tay, có được loại thêm ảnh không và dựa vào tiêu chí nào?
   - Giả định tạm của Claude: cả (a) và (b) đều làm. Xem `data-validation-checklist.md` mục G.

12. (22/12/2026) Thông báo Classroom mới chỉ ghi: nộp slide thuyết trình trước 10/01/2027, nộp báo cáo đã chỉnh sửa trước 01/02/2027 tại cổng Viện. Vậy file Word báo cáo đầy đủ có phải nộp lên Classroom trước 10/01 không, hay chỉ nộp một lần ở cổng sau khi chỉnh theo cô?
   - Trả lời: (chưa hỏi). Giả định tạm: vẫn viết xong Word trước 10/01 và sẵn sàng nộp nếu cô yêu cầu.
