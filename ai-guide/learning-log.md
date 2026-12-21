# Nhật ký học

> Ghi sau mỗi buổi: ngày, học gì, hiểu chắc gì, chưa chắc gì, việc tiếp theo.

## 13/12/2026
- Đã đọc yêu cầu của cô (Final_Project_Instructions.pdf), lập kế hoạch và quy tắc hướng dẫn.
- Việc tiếp theo: chọn đề tài, hỏi cô các câu ở bước 0.2.

## 17/12/2026: Bài 01
- Đã học: mô hình và tham số, HOG + SVM so với CNN, baseline.
- Câu 1 (khác biệt HOG+SVM và CNN): đúng ý chính, cần nói rõ thứ do người thiết kế là "đặc trưng".
- Câu 2 (CNN 80%, HOG+SVM 78%): lập luận về chi phí và thời gian tốt. Cần bổ sung: 2% có thể nằm trong độ dao động theo seed, nên chưa đủ bằng chứng.
- Câu 3 (vì sao cùng cách chia tập và độ đo): mới đúng nửa, thiếu "cùng cách chia tập".
- Chưa chắc: lý do cần cùng cách chia tập, khái niệm dao động theo seed.
- Việc tiếp: chạy prompt Codex 01, đọc Word Bài 01, sang Bài 02 (train / validation / test).

## 20/12/2026: Bài 02 và xem trước ngưỡng, ROC
- Bài 02 (train/validation/test, rò rỉ dữ liệu, seed): điểm khoảng 1,5 trên 4. Chấm chi tiết ở `lesson-02-review.docx`.
- Câu 1: đúng ý "test đã bị lấy vào", nhưng nhầm cơ chế (nghĩ mô hình học thuộc test; thật ra là thiên lệch do chọn lọc).
- Câu 2: nhầm: nghĩ chia theo lớp để khỏi lẫn với train/test; thật ra để mỗi lớp đủ và đều trong validation.
- Câu 3: sai: nghĩ ảnh trùng không ảnh hưởng validation; thật ra làm điểm cao giả.
- Câu 4: kết luận đúng (chưa kết luận được), nhưng định nghĩa seed sai (nhầm với epoch).
- Chưa chắc: seed và epoch, rò rỉ qua ảnh trùng, vì sao chọn theo test là sai.
- Đã giải thích ngưỡng, false negative, ROC trong `preview-threshold-and-roc.docx`. An chưa tự trả lời được hai câu ROC, sẽ hỏi lại ở Bài 11.
- Việc tiếp: An trả lời 2 câu kiểm tra lại cuối `lesson-02-review.docx`, rồi mới sang Bài 03.

## 20/12/2026 (tiếp): chấm câu kiểm tra lại Bài 02
- Câu 1 (vì sao chọn theo validation, không theo test): đúng một nửa. Phân biệt được vai trò hai tập, nhưng chưa nói lý do: tập dùng để chọn thì điểm bị thổi phồng, test phải giữ nguyên để có con số trung thực.
- Câu 2 (99% validation, 80% test): chưa trả lời đúng câu hỏi (An ghi "nó đúng mà", không nêu nghi ngờ hay cách kiểm tra). Đáp án: nghi rò rỉ train-validation (ảnh trùng, tăng cường trước khi chia), kiểm tra bằng dò ảnh trùng, đọc mã chia tập, so điểm ba tập.
- Đã sửa trong `lesson-03-image-data-validation.docx` mục 0. Chưa chắc: dấu hiệu chênh lệch giữa validation và test.
- Đã chuyển sang Bài 03 (kiểm chứng dữ liệu ảnh). Việc tiếp: An trả lời 3 câu cuối Bài 03.

## 20/12/2026 (tiếp): chấm Bài 03
- Câu 1 (mã băm tệp vs cảm nhận): đúng nửa đầu (hai ảnh khác nhau thì mã băm tệp khác). Thiếu nửa sau: mã băm tệp chỉ bắt bản sao giống từng byte; cùng một ảnh bị đổi kích thước hoặc nén lại thì mã tệp đổi hoàn toàn, phải dùng mã băm cảm nhận.
- Câu 2 (ảnh trùng train và test): đúng.
- Câu 3 (không dùng mô hình đã train để loại ảnh test): đúng ý "test chỉ dùng một lần", nhưng cơ chế nhầm: chạy dự đoán không làm mô hình học test. Lý do thật: loại những ảnh mô hình đoán sai làm test dễ đi, điểm cao giả (tiêu chí loại phụ thuộc vào kết quả mô hình).
- **Lỗi lặp lại:** An hay nghĩ "mô hình tiếp xúc test thì học thuộc test". Cần nhớ: dự đoán không cập nhật trọng số. Vấn đề là thiên lệch do lựa chọn, không phải học thuộc. Phải nhắc lại khi dạy các bài sau.
- Việc tiếp: Codex chạy bước kiểm chứng dữ liệu, An xem mẫu bằng mắt.

## 21/12/2026: xem bảng gần trùng
- An xem khoảng cách 0 (hầu hết cùng ảnh), 4 (15/16), 6 (8/20, khớp Claude), 8 (ban đầu bảo không có cặp nào, sau thừa nhận xem chưa kỹ, Claude thấy ~2/20).
- An chưa biết chọn ngưỡng theo tiêu chí gì. Đã dạy: ngưỡng là cân bằng giữa hai loại sai (bỏ sót ảnh trùng thật, và loại nhầm ảnh không trùng), đo bằng tỉ lệ cặp thật trong mẫu xem tại từng khoảng cách.
- Việc tiếp: An hiểu và chốt ngưỡng, xem hai cặp nhãn mâu thuẫn, xem bảng ngoại lai.

## 21/12/2026 (tiếp): thứ tự làm sạch, tách validation, tăng cường
- An trả lời thứ tự: loại trùng, tăng cường, tách validation. Đúng bước đầu (làm sạch trước). Sai: đặt tăng cường trước khi tách, và nghĩ validation là bước cuối. Đúng là: làm sạch, tách validation, rồi tăng cường chỉ trên train (làm ngay lúc huấn luyện).
- Đây là mục 4 của Bài 02 (rò rỉ do tăng cường trước khi chia) mà An chưa vận dụng được. Cần nhắc lại ở Bài 04.

## 21/12/2026: Bài 04 (tiền xử lý, tăng cường)
- Q1 gần đúng nhưng nhầm: tiền xử lý là bước cố định cho mọi tập để máy đọc được ảnh (resize, chuẩn hoá), không phải "làm sạch dữ liệu" (làm sạch là bước trước). Tăng cường: đúng ý chống overfitting, nhưng không tạo thêm file, và chỉ cho train.
- Q2 đúng. Q3 đúng ý chính (bản gần giống nằm ở train và val nên điểm val cao giả). Q4 không biết (chuẩn hoá bằng thống kê tính cả test là rò rỉ thông tin test). Q5 đúng (lật dọc, xoay mạnh), thiếu lý do: ít ai chụp món ngược, ảnh không giống thực tế.
- 13 cặp d=6: An chọn đúng 4 cặp cùng lớp là trùng.

## 21/12/2026: chia train/validation
- Câu hỏi: vì sao lưu train.csv/val.csv thay vì chia lại bằng cùng seed ở mỗi máy? An trả lời "đỡ phải chia lại từ đầu" (chỉ đúng về tiện lợi). Ý chính còn thiếu: đảm bảo hai máy dùng đúng cùng danh sách dù khác phiên bản thư viện, hệ điều hành, thứ tự đọc file; không bị đổi ngầm khi danh sách đầu vào đổi; có file để kiểm tra và đưa vào báo cáo.

## 21/12/2026: Bài 05 (HOG + SVM) đã soạn, chờ An đọc và trả lời 6 câu.
