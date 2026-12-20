# Dàn ý báo cáo (An tự viết, Claude chỉ gợi ý câu hỏi)

> Dựa trên mục 5 của `Final_Project_Instructions.pdf`. Mỗi phần có: mục đích, câu hỏi gợi ý để An tự trả lời bằng lời của mình, và bằng chứng (hình, bảng) cần có.
> Nhắc: cô hỏi trên những gì viết trong báo cáo, nên chỉ viết cái mình hiểu. Code đặt ở phụ lục, không đặt trong thân bài.
> Claude không viết câu chữ thay An. Khi có bản nháp, đưa cho Claude để nhận xét chỗ thiếu và chỗ yếu.

## Trang bìa
- Số nhóm (Team 08), tên và MSSV thành viên, ngày hoàn thành, bảng đóng góp của từng người, **khai báo công cụ AI** (dùng vào việc gì).

## Abstract (tối đa 150 từ)
Viết **sau cùng**. Gồm: bài toán, dữ liệu, phương pháp, kết quả chính, kết luận chính.

## 1. Đặt vấn đề và phạm vi
Câu hỏi gợi ý:
- Bài toán là gì, ai cần, dùng vào việc gì?
- Vì sao deep learning hợp bài toán này, mà đặc trưng tự thiết kế chưa đủ? (Ghi như giả thuyết, bằng chứng ở mục 5.)
- Phạm vi: dùng bao nhiêu lớp, bao nhiêu ảnh, vì sao cắt như vậy?
- **Non-goals:** những gì nhóm không giải quyết (ví dụ không ước lượng calo, không món Việt, không ảnh nhiều món, không triển khai thật).
- Lợi ích và rủi ro thực tế của việc áp dụng.

## 2. Tổng quan tài liệu
Câu hỏi gợi ý:
- Bài toán nhận diện món ăn đã có ai làm gì, bằng phương pháp nào, kết quả ra sao?
- Từ công trình đó, nhóm rút ra điều gì để chọn baseline, kiến trúc, độ đo?
- Chọn **vài** công trình hiểu kỹ, không liệt kê dài. Ghi nguồn theo yêu cầu của cô (nếu không được để trong thân thì đặt phụ lục).

## 3. Chuẩn bị dữ liệu (trọng số lớn, 20% điểm)
- Nguồn gốc, giấy phép, **ghi nhận cô cho phép dùng trong đồ án**.
- Cách cắt tập con (nếu có): số lớp, seed, danh sách lớp.
- Cách chia: train, validation (tách từ train), test (do cô chia sẵn, không đụng).
- **Mục "Data validation"** theo `data-validation-checklist.md`:
  - số lượng thực tế so với công bố; ảnh hỏng; kích thước; độ sáng;
  - **trùng lặp** trong từng tập và giữa train với test;
  - chất lượng nhãn (kiểm mẫu bằng mắt, có bao nhiêu nhãn sai);
  - phân bố, thiên lệch; thông tin cá nhân;
  - rò rỉ; cách đảm bảo test không dùng khi huấn luyện.
- Augmentation: chỉ áp dụng trên train, sau khi chia tập.
- Bằng chứng cần có: bảng số liệu, biểu đồ, ảnh mẫu, ghi chú những gì đã xem bằng mắt.

## 4. Phương pháp đề xuất
- Mô hình không deep learning (HOG + SVM): vì sao chọn, tham số chính, ý nghĩa từng tham số.
- CNN tự xây: kiến trúc, mỗi tầng làm gì.
- Mô hình transfer (ResNet-50 hoặc EfficientNet): vì sao chọn, đóng băng phần nào, fine-tune phần nào.
- (Nhẹ) ViT và demo.
- Quy trình huấn luyện: hàm mất mát, bộ tối ưu, tốc độ học, batch size, số epoch, seed.
- **Cách chọn kiến trúc và siêu tham số trên validation**, và **cách chọn checkpoint** (độ đo nào, vì sao).
- Mô tả mỗi tham số: nó là gì, vì sao chọn giá trị này.
- **Tiểu mục cuối: Evaluation protocol**, khai báo độ đo và tiêu chí thành công **trước khi có kết quả**: top-1, top-5, macro F1, confusion matrix; vì sao chọn các độ đo này.

## 5. Kết quả thực nghiệm
- Kết quả đối chiếu với protocol đã khai báo: baseline so với deep learning.
- So sánh các kiến trúc **trên validation** để chứng minh lựa chọn (ví dụ có và không BatchNorm).
- Kết quả cuối **trên test, chạy một lần**.
- Độ dao động theo seed (nếu có nhiều seed).
- Phân tích lỗi: confusion matrix, các món hay bị nhầm, Grad-CAM.
- Mỗi khẳng định chính phải trỏ tới một hình hoặc bảng do nhóm tạo.

## 6. Kết luận và thảo luận
- Học được gì, điều gì bất ngờ.
- **Deep learning có thật sự xứng đáng ở đây không?** (trả lời thẳng, dựa trên bằng chứng)
- Lợi, hại khi áp dụng thực tế.
- Hạn chế trung thực (dữ liệu, tập con, số seed, nhãn nhiễu...).
- Điểm cần tinh chỉnh và hướng phát triển nếu làm tiếp.

## Phụ lục
- Chi tiết tái lập: seed, cấu hình đầy đủ, môi trường.
- Toàn bộ code.
- Nguồn tham khảo (nếu cô yêu cầu đặt ở phụ lục).
