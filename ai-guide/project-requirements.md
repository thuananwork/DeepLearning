# Yêu cầu đồ án môn Mạng nơ-ron và Học sâu (Thạc sĩ)

> File này là bản chuẩn hoá yêu cầu của cô. Cả nhóm bám theo file này trong suốt quá trình làm.
> Nhóm: 2 người. Cập nhật lần đầu: 22/11/2026.

## 1. Bản chất của môn học

- Môn học gồm ba mảng liên quan: data learning, machine learning, deep learning.
- **Dữ liệu là phần quan trọng nhất của môn.** Cô ưu tiên việc phân tích dữ liệu rõ ràng và kiểm chứng kỹ hơn việc chạy ra mô hình đẹp.
- Mỗi bài toán có cách kiểm chứng dữ liệu khác nhau, nên nhóm phải tự thiết kế cách kiểm chứng cho đúng bài toán của mình.

## 2. Những việc nhóm bắt buộc phải làm

1. **Chọn bài toán và xác định phạm vi đề tài.** Phạm vi quyết định dữ liệu cần thu thập, nên phải chốt sớm và ghi rõ.
2. **Phân tích và kiểm chứng dữ liệu** (xem file `data-validation-checklist.md`).
3. **Chọn phương pháp trong deep learning** để giải quyết bài toán, sử dụng các mô hình đã có (pretrained, kiến trúc có sẵn), không cần tự phát minh mô hình.
4. **Huấn luyện mô hình** thực tế trên bài toán đã chọn.
5. **Đánh giá mô hình theo điểm mạnh, điểm yếu.**
6. **Dùng nhiều độ đo** để chứng minh mô hình hoạt động hiệu quả (không chỉ accuracy).
7. **Đưa ra phân tích** của mô hình, bám theo hướng mục tiêu đã đặt ra ban đầu.

## 3. Yêu cầu về dữ liệu

- Dùng bộ dữ liệu **đã public, cỡ vài chục nghìn mẫu**.
- **Không chọn bộ dữ liệu quá nổi tiếng** (kiểu MNIST, CIFAR, ImageNet...). Vì bộ nổi tiếng thì ai cũng biết là sạch, còn đề tài này cần nhóm tự phân tích.
- Phải đọc kỹ thông tin của bộ dữ liệu: **giới hạn phạm vi sử dụng** (license, mục đích cho phép, nguồn thu thập, điều kiện thu thập).
- Phải biết rõ tổng số mẫu, và kiểm chứng như thế nào.
- Quy trình kiểm chứng gồm hai lớp:
  - **Máy kiểm chứng trước** (script tự động).
  - **Con người kiểm chứng lại** (xem tay mẫu) trước khi bắt đầu dùng dữ liệu.

### Ví dụ cô đưa ra (với dữ liệu ảnh)

- Có bao nhiêu ảnh mở được, bao nhiêu ảnh lỗi.
- Tính độ biến thiên độ sáng của từng ảnh, rồi tính giá trị trung bình toàn bộ.
- Máy đánh dấu khoảng 10% là outlier thì người phải xem lại bằng mắt để xác nhận.
- Kiểm tra dữ liệu có bị mất cân bằng giữa các lớp hay không.

## 4. Cách cô chấm điểm

| Cô chấm | Cô không chấm |
|---|---|
| Hiểu vấn đề, hiểu bài toán | Độ chính xác của mô hình |
| Hiểu từng tham số dùng để làm gì | Đúng/sai của kết quả |
| Hiểu thuật toán, mô hình đã dùng | |
| **Độ hợp lý** của lựa chọn và lập luận | |

- Buổi cuối **chỉ cần chuẩn bị slide**, cô chấm dựa trên slide báo cáo.
- Sau khi chấm, cô sẽ yêu cầu chỉnh sửa.

## 5. Yêu cầu về cuốn báo cáo (cô sẽ gửi yêu cầu cụ thể sau)

- **Không dùng AI để viết** báo cáo.
- **Không ghi source (nguồn, link) trong phần thân báo cáo.** Nếu cần thiết thì đặt trong phần phụ lục.
- Chờ cô gửi yêu cầu chi tiết, sau đó bổ sung vào file này.

## 6. Mốc việc cần theo dõi

- [ ] Chốt đề tài và phạm vi (ghi rõ trong 1 đoạn)
- [ ] Chốt bộ dữ liệu, đọc kỹ license và phạm vi sử dụng
- [ ] Máy kiểm chứng dữ liệu
- [ ] Người kiểm chứng lại dữ liệu (ghi lại mẫu đã xem)
- [ ] Chọn phương pháp và mô hình có sẵn, giải thích lý do chọn
- [ ] Huấn luyện, ghi lại các tham số và ý nghĩa từng tham số
- [ ] Đánh giá bằng nhiều độ đo, nêu điểm mạnh và điểm yếu
- [ ] Phân tích lỗi và phân tích theo hướng mục tiêu
- [ ] Làm slide báo cáo
- [ ] Chỉnh sửa theo yêu cầu của cô
- [ ] Viết báo cáo (tự viết, không để source trong thân bài)

## 7. Câu hỏi nên hỏi lại cô (nếu chưa rõ)

- Số lượng mẫu tối thiểu cô mong muốn là bao nhiêu (vài chục nghìn là khoảng nào)?
- Có giới hạn loại dữ liệu (ảnh, văn bản, âm thanh) không, hay chọn tự do?
- Hạn nộp slide và báo cáo là khi nào?

---

## 8. Cập nhật 13/12/2026: theo `Final_Project_Instructions.pdf` và lời cô dặn thêm

Bản dịch đầy đủ nằm ở `final-project-ban-dich.md`. Chỗ nào file này mâu thuẫn với PDF thì **theo PDF**, và hỏi lại cô nếu còn nghi ngờ.

### 8.1 Cách cô chấm (lời cô nói thêm)
- Khoảng **80% điểm là việc hiểu luồng hoạt động** của đề tài, không phải kết quả. Không ưu tiên hoàn thiện sản phẩm.
- Phải nắm được: **quy trình thực nghiệm**, **nền tảng lý thuyết nằm ở đâu**, làm xong thì **quan sát kết quả để rút ra kết luận**.
- Kết luận dựa trên hướng thực tế của đề tài, có thể có lợi hoặc có hại.
- Phải chỉ ra: chỗ nào cần **điều chỉnh/phát triển** trong tương lai, chỗ nào cần **tinh chỉnh**, để biết nếu muốn làm đề tài này tiếp thì định hướng thế nào.
- Gợi ý cách chuẩn bị: với mỗi tham số, mỗi bước trong quy trình, nhóm phải nói được "để làm gì" và "vì sao chọn giá trị này".

### 8.2 Những điểm mới từ PDF cần thêm vào kế hoạch
- Bài toán phải **bảo vệ được vì sao dùng deep learning** (so với mô hình đơn giản).
- Phải có **ít nhất 1 baseline** mà deep learning phải thắng.
- Phải nêu **non-goals** (những gì không làm).
- **Khai báo độ đo và tiêu chí thành công trước** khi chạy thí nghiệm cuối.
- Cố định **seed**, chạy nhiều seed nếu kết quả dao động; chọn siêu tham số trên **validation**, chạm **test** đúng một lần.
- Báo cáo có: trang bìa (nhóm, tên + MSSV, ngày, bảng đóng góp, **khai báo công cụ AI**), abstract tối đa 150 từ, 6 phần, **code đặt ở phụ lục**.
- Có thêm mục **Tổng quan tài liệu** (10% điểm).
- Lưu ý: PDF cho phép dùng công cụ AI nếu khai báo, còn lời cô nói miệng là không dùng AI để viết báo cáo. **Hỏi lại cô cho chắc.**

### 8.3 Hạn nộp

| Việc | Hạn | Nơi nộp |
|---|---|---|
| Slide thuyết trình | **trước 10/01/2027** | Classroom (thông báo 22/12/2026 chỉ nhắc slide, chưa rõ có nộp Word kèm không) |
| Báo cáo đã chỉnh sửa (bản chốt) | **trước 01/02/2027** | Cổng nộp bài của Viện sau đại học |

Còn khoảng 4 tuần đến hạn slide và 7 tuần đến hạn báo cáo (tính từ 13/12/2026). Slide nộp trước, sau khi cô chấm và yêu cầu chỉnh sửa thì mới tổng hợp bản chốt.

### 8.4 Lịch gợi ý (tự quản lý)
- Đến ~20/12: chốt đề tài, phạm vi, non-goals, bộ dữ liệu (đọc license).
- ~20/12 đến 27/12: kiểm chứng dữ liệu (máy rồi người), chia tập, baseline.
- ~27/12 đến 04/01: huấn luyện mô hình deep learning, ghi lại ý nghĩa từng tham số, chạy nhiều seed.
- ~04/01 đến 10/01: đánh giá, phân tích kết luận, làm slide + hoàn thiện file Word, nộp slide Classroom.
- 10/01 đến 01/02: chỉnh theo yêu cầu của cô, viết báo cáo bản chốt, nộp cổng Viện.

---

## 9. Cập nhật 13/12/2026 (lời cô dặn thêm) và đề tài đã chốt

### 9.1 Đề tài đã chốt
**Phân loại hình ảnh món ăn bằng CNN** (dữ liệu chính: Food-101). Chi tiết, đánh giá và phạm vi: xem `topic-food101.md`.

### 9.2 Về việc chọn đề tài (mục 1 của PDF)
- Phải **giải thích vì sao chọn đề tài này** và **thuyết phục được người nghe**.
- Phải bảo vệ được vì sao deep learning là công cụ đúng, so với mô hình đơn giản. Lập luận này nằm trong `topic-food101.md`.

### 9.3 Về dữ liệu (mục 2 của PDF)
- Dữ liệu phải **khớp với đề tài**.
- Được lấy dữ liệu khác, miễn là **bản quyền cho phép trên toàn bộ tập dữ liệu**.
- Dữ liệu tự tạo cũng được, nhưng cũng phải khớp với đề tài.
- Trong báo cáo **bắt buộc có hẳn một mục về dữ liệu**.
- Kiểm tra chất lượng dữ liệu và nhãn (nếu có nhãn), xem có cần điều chỉnh gì không.
- **Không tin công bố của người làm ra dữ liệu, phải kiểm tra lại hết.** Ngay ở bước dữ liệu phải đảm bảo dữ liệu đúng và An nắm chắc được dữ liệu.
- **Kiểm tra dữ liệu có bị trùng lặp hay không.**

---

## 10. Cập nhật 13/12/2026 (lời cô dặn thêm lần 2)

### 10.1 Dữ liệu
- Dữ liệu cần là **dữ liệu gốc, không bị nhân bản**. Phải kiểm tra kỹ.
- Hệ quả cho nhóm: ảnh trùng phải được phát hiện (trùng hệt và gần trùng), và việc **tăng cường dữ liệu (augmentation) chỉ làm sau khi đã chia tập, chỉ trên tập train, tạo ảnh ngay lúc huấn luyện**, không lưu thành mẫu mới để tính vào số lượng hay đưa sang val/test.

### 10.2 Phương pháp thực nghiệm (mục 3 của PDF)
- Các điểm trong mục 3 chỉ là **hướng dẫn, không cần tuân thủ 100%**.
- Có thể thêm **một mô hình không thuộc deep learning** để chứng minh: nếu không có deep learning thì mô hình chỉ đạt mức này, còn có deep learning thì tỷ lệ tăng lên.
- Phải có **so sánh và chứng minh**.
- Nếu đã có **nghiên cứu khác** làm cùng bài toán thì **phần baseline không cần tự làm**, có thể so sánh phương pháp của nhóm với phương pháp của họ.

### 10.3 Độ đo đánh giá (mục 4 của PDF)
- Độ đo **buộc phải đi theo bài toán** (ảnh thì dùng độ đo của bài toán xử lý ảnh).
- Phải có **trên 2 độ đo, khoảng 3 độ đo là ổn**.
- Phải **tìm hiểu và nắm vững từng độ đo** (đo cái gì, tính thế nào, vì sao hợp với bài toán, khi nào đánh lừa).

### 10.4 Cách cô hỏi
- **Cái gì viết trong báo cáo thì cô sẽ hỏi trên đó.** Nên mọi câu, hình, bảng, tham số trong báo cáo phải giải thích được. Không đưa vào báo cáo thứ mình chưa hiểu.

---

## 11. Cập nhật 14/12/2026 (lời cô dặn thêm lần 3)

- Cô đã **cho sẵn tập train và tập test riêng**. Tập validation **tách từ train**.
- **Test tuyệt đối không được dùng trong quá trình huấn luyện mô hình.**
- Được thiết kế **nhiều kiến trúc**, báo cáo chỉ **một** (kèm lý do), nhưng việc chọn phải **dựa trên tập validation**. Ví dụ: so sánh có và không có BatchNorm thì phải chứng minh cũng trên tập validation.
- Phải có **chọn checkpoint tốt nhất**. Chọn dựa trên độ đo nào thì **tuỳ bài toán**, nếu được thì ưu tiên một độ đo phù hợp (cô nói một từ mà ghi chưa chắc, xem `questions-for-lecturer.md`).

---

## 11. Cập nhật 14/12/2026 (cô trả lời các câu hỏi)

### 11.1 Quy tắc train, validation, test
- Cô **đã tách sẵn train và test**. Validation tách từ tập train.
- **Test tuyệt đối không được dùng trong quá trình huấn luyện.**
- Được thiết kế nhiều kiến trúc, báo cáo chỉ một kiến trúc với lý do, nhưng lý do phải dựa trên **validation**. Ví dụ so sánh có BatchNorm và không có BatchNorm, chứng minh trên validation.
- Có chọn **checkpoint tốt nhất**, dựa trên độ đo nào thì tuỳ bài toán, nên ưu tiên theo hướng cô gợi ý (An ghi là "betchvanode", theo mình hiểu là best validation loss, cần xác nhận).

### 11.2 Trả lời các câu hỏi đã hỏi cô
| # | Câu hỏi | Cô trả lời |
|---|---|---|
| 1 | Food-101 có quá nổi tiếng không | Không vấn đề. Máy đủ mạnh thì chạy cả tập, không thì **cắt một phần** từ tập này |
| 2 | Giấy phép chỉ cho dùng khoa học | Không đáp ứng "toàn bộ tập", nhưng **được phép dùng một phần hoặc toàn bộ** trong đồ án thạc sĩ này |
| 3 | So với kết quả công bố hay tự chạy baseline | Giao cho nhóm đề xuất (xem `topic-food101.md` mục 9) |
| 4 | Giảm số lớp, số ảnh; bao nhiêu seed | Được giảm. Nhóm đề xuất (xem `topic-food101.md` mục 9) |
| 5 | ViT và demo web | **Có cần thiết nhưng không cần quá để tâm** |
| 6 | Dùng AI | **Tự viết hết** báo cáo, nhưng được hỗ trợ |
| 7 | File Word trên Classroom | Là **bản báo cáo đầy đủ**, An tự viết, Claude chỉ đưa dàn ý và hướng dẫn (cô trả lời trước đó; thông báo Classroom 22/12/2026 chỉ nhắc nộp slide, xem câu 12) |
| 8 | Ngày thuyết trình | **17/01/2027** |

### 11.3 Hệ quả đối với mốc thời gian
- **Slide nộp Classroom trước 10/01/2027.** Báo cáo Word đầy đủ vẫn cần xong trước ngày này (cô hỏi theo báo cáo, thuyết trình 17/01), nên vẫn viết song song với làm thí nghiệm, không để cuối. Có nộp Word lên Classroom hay không: chờ cô xác nhận (câu 12).
- Thuyết trình ngày **17/01/2027**.
- Sau khi cô chấm sẽ yêu cầu chỉnh sửa, báo cáo đã chỉnh sửa nộp cổng Viện sau đại học trước **01/02/2027**.
