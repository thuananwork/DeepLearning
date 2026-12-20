# Checklist phân tích và kiểm chứng dữ liệu

> Mỗi bước ghi lại: **cách làm, kết quả, quyết định xử lý** (để đưa vào slide).
> Nguyên tắc của cô: máy kiểm chứng trước, người kiểm chứng lại sau, rồi mới dùng.

## A. Thông tin về bộ dữ liệu (đọc trước khi tải)

- [ ] Tên, nguồn gốc, tác giả, năm công bố
- [ ] License và giới hạn phạm vi sử dụng (học thuật, phi thương mại...)
- [ ] Dữ liệu được thu thập thế nào, ai gán nhãn, gán nhãn bằng cách nào
- [ ] Tổng số mẫu công bố, số lớp, định dạng
- [ ] Tập train/val/test có sẵn hay phải tự chia; có rò rỉ dữ liệu giữa các tập không

## B. Kiểm chứng bằng máy

### Chung cho mọi loại dữ liệu
- [ ] Đếm tổng số mẫu thực tế so với số công bố
- [ ] Mẫu lỗi, mẫu không đọc được, mẫu rỗng
- [ ] Mẫu trùng lặp (hash, hoặc độ tương đồng)
- [ ] Mẫu thiếu nhãn, nhãn không hợp lệ
- [ ] Phân bố nhãn, tỷ lệ giữa lớp lớn nhất và lớp nhỏ nhất (mất cân bằng)
- [ ] Phát hiện outlier (ví dụ khoảng 10% mẫu bị máy đánh dấu)

### Nếu là ảnh
- [ ] Bao nhiêu ảnh mở được
- [ ] Kích thước, tỷ lệ, số kênh màu
- [ ] Độ sáng: tính trung bình và độ biến thiên từng ảnh, rồi trung bình toàn bộ
- [ ] Ảnh quá tối, quá sáng, mờ, gần như đồng màu
- [ ] Ảnh trùng hoặc gần trùng giữa train và test

### Nếu là văn bản
- [ ] Độ dài câu (phân bố, trung bình, outlier)
- [ ] Câu rỗng, ký tự lạ, lỗi mã hoá, ngôn ngữ lẫn
- [ ] Câu trùng, câu giống nhau nhưng khác nhãn (nhãn mâu thuẫn)
- [ ] Từ vựng, tần suất từ

### Nếu là âm thanh / tín hiệu
- [ ] Độ dài, tần số lấy mẫu, đoạn im lặng
- [ ] Clip bị cắt, nhiễu, biên độ bất thường

## C. Người kiểm chứng lại

- [ ] Xem tay một mẫu ngẫu nhiên theo từng lớp (ghi số lượng đã xem)
- [ ] Xem lại toàn bộ outlier mà máy đánh dấu: thật sự lỗi hay chỉ hiếm gặp
- [ ] Xem một mẫu nhãn để ước lượng tỷ lệ gán nhãn sai
- [ ] Hai thành viên cùng xem một phần mẫu để so sánh mức đồng thuận
- [ ] Ghi quyết định: giữ, loại bỏ, hay gán nhãn lại, kèm lý do

## D. Kết luận về dữ liệu (đưa vào slide)

- [ ] Tổng số mẫu ban đầu và số mẫu sau làm sạch
- [ ] Các vấn đề đã tìm thấy và cách xử lý
- [ ] Những hạn chế còn lại của dữ liệu và ảnh hưởng đến kết quả
- [ ] Phạm vi mà mô hình được phép kết luận (không suy rộng ra ngoài dữ liệu)

---

## E. Bổ sung theo lời cô (13/12/2026)

- [ ] **Không tin số liệu công bố của tác giả bộ dữ liệu.** Mỗi con số công bố (số mẫu, số lớp, tỷ lệ nhãn đúng) đều phải tự đếm và tự kiểm lại.
- [ ] Dữ liệu và nhãn **khớp với đề tài** đã chọn (dữ liệu có đúng là thứ bài toán cần không).
- [ ] **Bản quyền cho phép trên toàn bộ tập dữ liệu**, không chỉ một phần. Nếu chỉ cho phép dùng khoa học thì ghi rõ giới hạn trong báo cáo.
- [ ] Kiểm tra trùng lặp **trong từng tập** và **giữa train và test** (trùng hệt bằng mã băm, gần trùng bằng mã băm cảm nhận).
- [ ] Ghi rõ có cần điều chỉnh gì với dữ liệu hoặc nhãn hay không, và vì sao.
- [ ] Báo cáo có **một mục riêng hẳn về dữ liệu**.

## G. Dữ liệu nằm ngoài các lớp đã train (cô bổ sung 20/12/2026)

Mô hình chỉ biết 101 món đã train. Ảnh không thuộc 101 món (không phải đồ ăn, món khác, ảnh hỏng) vẫn bị mô hình ép vào một trong 101 lớp. Có hai chỗ xử lý:

**G1. Trong dữ liệu (lúc kiểm chứng, trước khi train)**
1. Quét ảnh không đọc được, quá nhỏ, gần như một màu.
2. Kiểm tra bằng mắt các nhóm nghi ngờ: ảnh không có món ăn (thực đơn, người, cảnh, logo), ảnh có nhiều món, ảnh nhãn sai rõ ràng. Lấy mẫu có hệ thống (ví dụ ảnh ngoại lai về độ sáng, kích thước, và mẫu ngẫu nhiên mỗi lớp), kết hợp máy tìm ứng viên rồi người duyệt.
3. **Tiêu chí loại phải viết ra từ trước** và áp dụng giống nhau cho mọi lớp.
4. **Không dùng kết quả của mô hình đã train để quyết định loại ảnh trong test** (như vậy là dùng test để chọn dữ liệu, thiên vị kết quả). Chỉ dùng kiểm tra bằng mắt và tiêu chí khách quan.
5. Không sửa hay xoá file trong `data/raw`. Lưu **danh sách loại bỏ** (tên file, lý do) thành một tệp riêng, đưa vào repo. Báo cáo ghi số ảnh loại ở từng lớp và tập.
6. Tập train của Food-101 cố ý có nhiễu; tập test đã được duyệt tay. Loại ảnh ở test chỉ khi hiển nhiên không hợp lệ, vì loại nhiều sẽ làm khác với số liệu công bố và khó so sánh. Ghi rõ điều này.

**G2. Khi dùng mô hình (demo, phân tích)**
1. Softmax luôn cho ra tổng xác suất bằng 1, nên ảnh lạ vẫn có một lớp "thắng". Phải nói rõ giới hạn này (mô hình đóng, chỉ biết 101 lớp).
2. Cách xử lý đề xuất: đặt **ngưỡng độ tin cậy** trên xác suất lớn nhất; dưới ngưỡng thì trả "không chắc / ngoài các lớp". Ngưỡng chọn trên **validation**, không bao giờ trên test. Đây là chỗ nối với câu cô hỏi về ngưỡng.
3. Đo thử bằng một ít ảnh ngoài (không phải món ăn, món ngoài 101 lớp) và báo cáo mô hình phản ứng thế nào. Lưu ý các ảnh này chỉ dùng để quan sát, không dùng để huấn luyện.

