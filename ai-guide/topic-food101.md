# Đề tài đã chốt: Phân loại hình ảnh món ăn bằng CNN (Food-101)

> Team 08. Cập nhật 13/12/2026. File này dùng để bám theo khi làm đề tài, và là nền cho mục 1 (đặt vấn đề) và mục 3 (dữ liệu) của báo cáo.

## 1. Mô tả của nhóm (nguyên văn ý)
Hệ thống tự động nhận diện tên món ăn từ ảnh chụp, ứng dụng trong app ăn uống, theo dõi dinh dưỡng, gợi ý nhà hàng.

Quy trình nhóm dự định:
1. Dữ liệu Food-101 (ETH Zurich), ~101.000 ảnh, 101 món, tải qua torchvision.
2. Tiền xử lý: đưa về cùng kích thước, chuẩn hoá pixel, tăng cường dữ liệu (xoay, lật, cắt, chỉnh màu).
3. Baseline: HOG + SVM (đặc trưng do con người thiết kế).
4. CNN cơ bản tự xây.
5. Transfer learning: ResNet-50, EfficientNet, rồi fine-tune.
6. Thử Vision Transformer (ViT) để so sánh với CNN.
7. Đánh giá: accuracy, top-5 accuracy, F1, confusion matrix, thời gian huấn luyện, kích thước mô hình.
8. Grad-CAM, phân tích các món hay bị nhầm.
9. Demo web bằng Gradio hoặc Streamlit.

## 2. Đối chiếu với yêu cầu của cô

| Yêu cầu | Tình trạng | Việc cần làm |
|---|---|---|
| Hợp deep learning, thuyết phục được người nghe | Hợp, nhưng phải chứng minh bằng thí nghiệm | Dùng baseline HOG + SVM để chứng minh, xem mục 3 |
| Dữ liệu khớp đề tài | Khớp (ảnh món ăn) | Nêu rõ giới hạn: ảnh chủ yếu từ nhà hàng phương Tây, không phải món Việt |
| **Không chọn bộ quá nổi tiếng** | **Rủi ro:** Food-101 là benchmark được dùng rộng rãi | Hỏi cô có chấp nhận không. Nếu có, nhấn mạnh phần tự kiểm chứng và phân tích (mục 4) |
| **Bản quyền cho phép trên toàn bộ tập** | **Rủi ro:** ảnh thuộc người dùng Foodspotting, không thuộc ETHZ, giấy phép chỉ nói dùng khoa học hợp lý (scientific fair use) | Ghi vào báo cáo: chỉ dùng học thuật, không phát tán lại, không thương mại. Hỏi cô xem có chấp nhận |
| Phạm vi vừa sức hai người, có non-goals | **Rủi ro:** quá rộng (9 thành phần) | Chia phần lõi và phần tùy chọn, xem mục 5 |
| Kiểm chứng dữ liệu, không tin công bố | Chưa làm | Xem mục 4 |
| Mục riêng về dữ liệu trong báo cáo | Chưa viết | Mục 3 của báo cáo |

## 3. Lập luận để thuyết phục người nghe (nháp, cần kiểm chứng bằng thí nghiệm)
Đây là **giả thuyết**, không được viết như kết quả. Phần chứng minh nằm ở thí nghiệm.

1. **Bài toán khó với đặc trưng tự thiết kế.** Cùng một món có thể trông rất khác nhau (cách bày, ánh sáng, góc chụp), còn các món khác nhau lại có thể giống nhau (nhiều món có màu và kết cấu gần giống). HOG chủ yếu nắm cạnh và hình dạng cục bộ, nên có thể không đủ để phân biệt.
2. **CNN tự học đặc trưng từ dữ liệu** theo từng tầng (cạnh, rồi kết cấu, rồi bộ phận món ăn). Đó là lý do kỳ vọng nó tốt hơn HOG.
3. **Chứng minh bằng thí nghiệm công bằng:** HOG + SVM so với CNN, cùng chia tập, cùng độ đo. Nếu CNN hơn rõ, lập luận đứng vững. Nếu HOG + SVM gần ngang, đó là một phát hiện trung thực, cô vẫn cho điểm.
4. **Ứng dụng thực tế:** app ăn uống, theo dõi dinh dưỡng, gợi ý nhà hàng.
5. **Phải nói luôn mặt trái (cô muốn kết luận "có lợi, có hại")**, ví dụ: dữ liệu thiên về ẩm thực phương Tây nên có thể không hợp với món Việt, một món bị nhận nhầm có thể dẫn đến thông tin dinh dưỡng sai.

## 4. Kiểm chứng dữ liệu Food-101 (không tin công bố, tự kiểm lại hết)
Thông tin công bố cần tự đếm lại: 101 lớp, 750 ảnh train và 250 ảnh test mỗi lớp (tổng 101.000), ảnh có cạnh dài tối đa 512 pixel, **tập test đã được người xem lại nhãn, còn tập train cố ý không làm sạch nên có nhãn sai và ảnh nhiễu**.

| Bước | Kiểm tra | Cách làm gợi ý |
|---|---|---|
| 1 | Tổng số ảnh, số ảnh mỗi lớp, đúng 750/250 không | Đếm tệp trong từng thư mục |
| 2 | Ảnh mở được, ảnh hỏng, kích thước, số kênh màu | Mở từng ảnh bằng script, ghi lỗi |
| 3 | Độ sáng và độ biến thiên độ sáng, outlier | Tính độ sáng từng ảnh, trung bình toàn bộ, xem lại bằng mắt các ảnh outlier |
| 4 | **Trùng lặp trong train, trong test** | Mã băm tệp (trùng hệt) |
| 5 | **Gần trùng, và giữa train với test (rò rỉ)** | Mã băm cảm nhận (perceptual hash), xem lại bằng mắt các cặp nghi ngờ |
| 6 | **Nhãn sai trong train** | Xem mẫu ngẫu nhiên mỗi lớp để ước lượng tỷ lệ nhãn sai. Sau khi có mô hình, xem lại các ảnh bị mô hình dự đoán trái nhãn với độ tự tin cao |
| 7 | Nhãn test có thật sự sạch không | Xem mẫu tập test, không tin lời công bố |
| 8 | Thông tin cá nhân (PII) | Một số ảnh có thể có tay hoặc một phần khuôn mặt người, kiểm tra và ghi nhận |
| 9 | Phân bố và thiên lệch | Dữ liệu cân bằng theo lớp, nhưng thiên về ẩm thực Bắc Mỹ và Tây Âu, ghi vào hạn chế |
| 10 | Chia tập | Tách tập validation **từ tập train** trước khi làm mô hình, fix seed. Tập test chỉ chạm một lần ở cuối |

**Lưu ý:** tập validation tách từ train sẽ có nhãn nhiễu giống train. Phải nói rõ điều này khi đọc kết quả. Tập test chỉ có 250 ảnh mỗi lớp, nên con số theo từng lớp sẽ dao động nhiều, không nên suy diễn quá mức.

## 5. Phạm vi đề xuất cho nhóm 2 người trong 4 tuần

**Phần lõi (bắt buộc làm, hiểu cặn kẽ):**
1. Kiểm chứng dữ liệu đầy đủ như mục 4.
2. Baseline HOG + SVM.
3. CNN nhỏ tự xây (để hiểu CNN học đặc trưng thế nào).
4. **Một** mô hình transfer learning (chọn ResNet-50 **hoặc** EfficientNet, chọn một trước).
5. Đánh giá bằng accuracy, top-5, F1 (macro), confusion matrix; thời gian huấn luyện và kích thước mô hình.
6. Phân tích lỗi: các món hay bị nhầm, Grad-CAM trên một số mẫu.
7. Kết luận có lợi, có hại, hướng phát triển.

**Phần tùy chọn (chỉ làm nếu còn thời gian, nếu không thì ghi vào non-goals):**
- Mô hình transfer thứ hai.
- Vision Transformer.
- Demo web Gradio hoặc Streamlit. Cô nói không ưu tiên hoàn thiện sản phẩm, nên đây là thứ nên làm sau cùng.

**Non-goals đề xuất:** không ước lượng calo hay dinh dưỡng, không nhận diện món Việt, không xử lý ảnh nhiều món, không xác định vị trí món trong ảnh, không triển khai thật cho người dùng.

## 6. Rủi ro tài nguyên
- 75.750 ảnh train và 25.250 ảnh test, 101 lớp. Cần **đo thử thời gian một epoch** trên Colab hoặc Kaggle trước khi cam kết số thí nghiệm.
- Nếu quá chậm: giảm độ phân giải ảnh, hoặc giảm số lớp (ví dụ lấy một nhóm 20-30 lớp). Nếu làm vậy phải ghi vào phạm vi kèm lý do.
- Chạy nhiều seed (ít nhất 3) với mô hình nhẹ. Với mô hình nặng, nếu chỉ chạy được 1 seed thì ghi rõ và nêu hạn chế.

## 7. Câu hỏi cần hỏi cô
1. Food-101 có bị coi là "bộ quá nổi tiếng" không? Nếu có, nhóm nên bổ sung gì (ví dụ một tập kiểm tra tự chụp nhỏ)?
2. Giấy phép chỉ cho phép dùng khoa học, như vậy có đáp ứng yêu cầu "bản quyền cho phép trên toàn bộ tập dữ liệu" không?
3. Giảm số lớp hoặc số ảnh vì giới hạn tài nguyên có được chấp nhận không?
4. Phần tùy chọn (ViT, demo web) có cần thiết cho điểm không?

---

## 8. Cập nhật 13/12/2026: phương pháp, so sánh và độ đo theo lời cô

### 8.1 Dữ liệu gốc, không nhân bản
- Phát hiện ảnh trùng hệt (mã băm tệp) và gần trùng (mã băm cảm nhận), cả trong từng tập và giữa train với test.
- Augmentation chỉ áp dụng lên train, tạo lúc huấn luyện, sau khi đã chia tập. Không lưu ảnh tăng cường thành mẫu mới. Số lượng mẫu trong báo cáo luôn là số ảnh gốc.

### 8.2 Hướng so sánh (không cần theo đúng 100% như PDF)
Có hai cách tạo "mốc so sánh", có thể dùng một hoặc cả hai:

| Cách | Ý nghĩa | Lưu ý |
|---|---|---|
| Mô hình không deep learning tự chạy (HOG + SVM) | Chứng minh "không có deep learning thì chỉ được mức này, có deep learning thì tăng lên" | Cùng chia tập, cùng độ đo với mô hình của nhóm |
| So với kết quả công bố của nghiên cứu khác trên Food-101 (cô nói được phép, khi đó không cần tự làm baseline) | Đặt kết quả của nhóm trong bối cảnh nghiên cứu đã có | Phải ghi rõ điều kiện của họ (chia tập, độ phân giải, mô hình). Số công bố chỉ so sánh công bằng khi cùng điều kiện, nếu không thì nêu rõ là chỉ tham khảo. Nguồn đặt ở phụ lục nếu cô yêu cầu |

Hiện nhóm đã có kế hoạch tự chạy HOG + SVM, giữ nguyên là hợp lý vì nhóm kiểm soát được điều kiện so sánh.

### 8.3 Độ đo đề xuất (cần nắm vững từng cái, khoảng 3 là ổn)
| Độ đo | Đo cái gì | Vì sao hợp bài toán |
|---|---|---|
| Top-1 accuracy | Tỷ lệ ảnh mô hình đoán đúng món ở lựa chọn đầu tiên | Cách đo cơ bản nhất của phân loại ảnh |
| Top-5 accuracy | Tỷ lệ ảnh có món đúng nằm trong 5 dự đoán cao nhất | Với 101 món giống nhau, app thực tế thường gợi ý vài lựa chọn cho người dùng chọn |
| Macro F1 | Trung bình F1 của từng lớp, mỗi lớp nặng như nhau | Cho biết mô hình có tốt đều trên mọi món hay chỉ tốt một số món |
| Confusion matrix (công cụ chẩn đoán, không phải một con số) | Món nào bị nhầm với món nào | Dùng để phân tích lỗi và kết luận |

Ghi chú: tập test của Food-101 có số ảnh bằng nhau cho mọi lớp (250 ảnh), nên top-1 accuracy ở đây sẽ trùng với trung bình recall của các lớp. Điều này cần kiểm tra lại bằng số liệu thật khi làm, không chỉ tin lời mình nói.

Khai báo độ đo và tiêu chí thành công **trước** khi chạy thí nghiệm cuối, ghi vào file với ngày tháng.

### 8.4 Nguyên tắc viết báo cáo
Cô hỏi theo những gì viết trong báo cáo. Mỗi hình, bảng, tham số và khẳng định trong báo cáo phải giải thích được. Phần nào chưa hiểu thì chưa đưa vào.

---

## 9. Cập nhật 14/12/2026: cách dùng train, validation, test cho Food-101

- **Test:** dùng tập test có sẵn của Food-101 (250 ảnh mỗi lớp, 25.250 ảnh). **Không dùng trong huấn luyện, không dùng để chọn gì cả.** Chỉ chạm một lần ở cuối.
- **Validation:** tách từ tập train (75.750 ảnh), phân tầng theo lớp, cố định seed. Tỷ lệ tách (ví dụ khoảng 10%) là một lựa chọn cần nêu lý do.
- **Trùng lặp:** kiểm tra và xử lý trùng **trước khi tách**, các ảnh trùng hoặc gần trùng phải nằm cùng một tập. Cũng kiểm tra trùng giữa train và test (để biết điểm test có bị thổi phồng không), nhưng **không sửa tập test**.
- **Chuẩn hoá ảnh:** trung bình và độ lệch chuẩn tính trên train.
- **Nhiều kiến trúc, báo cáo một:** có thể thử vài biến thể (ví dụ có hoặc không BatchNorm, độ sâu khác nhau). Chọn một kiến trúc chính dựa trên **validation**, nêu lý do trong báo cáo.
- **Chọn checkpoint:** sau mỗi epoch đo trên validation, giữ checkpoint tốt nhất. Phương án độ đo chọn checkpoint: validation loss hoặc validation macro F1 hoặc validation top-1. Đề xuất tạm: dùng độ đo chính đã khai báo (macro F1) và nêu lý do, **cần xác nhận với cô**.
- **Hạn chế cần nói trong báo cáo:** nhãn tập train có nhiễu (cố ý), nên validation tách từ train cũng nhiễu. Điểm validation có thể thấp hơn hoặc bất ổn hơn điểm trên test đã được người xem lại.

---

## 9. Quyết định sau khi cô trả lời (14/12/2026) và đề xuất của Claude

### 9.1 Giấy phép
Cô xác nhận không đáp ứng "toàn bộ tập" theo nghĩa bản quyền, nhưng **được phép dùng một phần hoặc toàn bộ trong đồ án thạc sĩ này**. Trong báo cáo vẫn ghi rõ: ảnh thuộc người dùng Foodspotting, chỉ dùng học thuật trong đồ án, không phát tán lại, không thương mại; và ghi nhận cô đã đồng ý cho dùng trong đồ án.

### 9.2 Cắt dữ liệu nếu máy không đủ mạnh (đề xuất)
Đề xuất giảm **số lớp**, giữ nguyên số ảnh mỗi lớp (750 train, 250 test) để thống kê theo lớp vẫn còn ý nghĩa.

| Phương án | Quy mô | Khi nào dùng |
|---|---|---|
| A. Cả 101 lớp | ~101.000 ảnh | Nếu thời gian huấn luyện đo thử cho thấy làm được |
| B. 30 lớp | 30.000 ảnh | Phù hợp "vài chục nghìn", cô nhắc |
| C. 20 lớp | 20.000 ảnh | Nếu B vẫn quá nặng |

Cách quyết định: **đo thử thời gian một epoch** của mô hình nặng nhất (ví dụ ResNet-50) trên phương án A, rồi nhân với số epoch, số kiến trúc, số seed. Nếu vượt ngân sách giờ GPU của nhóm (nền tảng miễn phí thường có giới hạn thời gian mỗi phiên) thì xuống B, rồi C.

Chọn lớp nào: đề xuất **chọn ngẫu nhiên có cố định seed** và ghi danh sách lớp vào báo cáo, để tránh bị hỏi "chọn lớp dễ cho kết quả đẹp". Nếu muốn có cặp món dễ nhầm để phân tích lỗi thì nói rõ đó là lựa chọn có chủ đích, không phải ngẫu nhiên.

Phải kiểm chứng dữ liệu trên **đúng tập con đã chọn** (và ghi cách cắt, ngày cắt, seed).

### 9.3 Baseline và so sánh (đề xuất)
- **So sánh chính:** tự chạy mô hình không deep learning (HOG + SVM) **trên cùng tập con, cùng chia tập, cùng độ phân giải và cùng độ đo** với mô hình deep learning. Chỉ như vậy mới so sánh công bằng và chứng minh được "có deep learning thì tăng lên".
- **Kết quả công bố của nghiên cứu khác:** chỉ để làm **bối cảnh tham khảo**, vì nếu nhóm cắt tập con (ít lớp hơn) thì con số công bố trên 101 lớp **không so sánh trực tiếp được**. Ghi rõ điều kiện của họ và đặt nguồn ở phụ lục.
- Nếu nhóm dùng cả 101 lớp thì có thể so thêm với số công bố, kèm lưu ý khác biệt điều kiện.

### 9.4 Số seed (đề xuất)
Mục tiêu: những khẳng định dễ dao động phải chạy nhiều seed.
- Khẳng định lớn, chênh lệch rõ (deep learning so với HOG + SVM): ít dao động, ít nhất 2-3 seed cho mô hình nhẹ, 1 seed cho mô hình nặng cũng chấp nhận được **nếu ghi rõ là hạn chế**.
- Khẳng định nhỏ (ví dụ BatchNorm có ích hay không, chênh vài phần trăm): **nên chạy 3 seed** để biết chênh lệch có vượt độ dao động không.
- Đây là đề xuất của Claude, không phải con số cô quy định. Nên báo cô ngắn gọn khi nộp.

### 9.5 ViT và demo web
Cô nói **cần thiết nhưng không cần quá để tâm**. Làm nhẹ:
- ViT: một mô hình ViT nhỏ đã huấn luyện sẵn, fine-tune để so sánh với CNN, không đào sâu.
- Demo: một trang Gradio đơn giản (tải ảnh lên, nhận tên món và độ tin cậy), làm **sau cùng**.

### 9.6 Quy trình chọn mô hình
Xem `mentor-rules.md` mục E (quy tắc 19 đến 24): test không dùng trong huấn luyện, mọi lựa chọn kiến trúc và checkpoint dựa trên validation.

## 10. Độ đo của dự án (cô chốt 20/12/2026, Claude đối chiếu)

**Cô chốt:** bài toán phân loại dùng nhóm độ đo **accuracy, precision, recall, F1-score, ROC, AUC** (và các độ đo tương tự).

| Độ đo | Cách dùng trong dự án (101 lớp) |
|---|---|
| Accuracy | Top-1 accuracy (đoán đúng món đứng đầu). Thêm top-5 vì nhiều món nhìn giống nhau |
| Precision, Recall, F1 | Tính cho từng lớp rồi lấy trung bình macro; báo cả bảng từng lớp |
| ROC, AUC | Kiểu một món so với phần còn lại, vẽ trung bình macro và vài lớp tiêu biểu; AUC macro |
| Bổ sung của nhóm | Confusion matrix, các cặp món hay nhầm nhất, thời gian dự đoán, kích thước mô hình |
| Không phải độ đo đánh giá | **Validation loss** dùng để chọn checkpoint tốt nhất (chốt từ trước, hoà thì xét top-1) |

Ghi chú:
- Test cân bằng 250 ảnh mỗi lớp nên top-1 gần bằng macro recall; phải giải thích vì sao vẫn báo cả macro F1 và phân tích từng lớp.
- ROC và AUC giờ là **độ đo bắt buộc** (trước đó mình xếp tuỳ chọn). Phải biết vì sao ROC có thể trông quá đẹp khi một lớp so với 100 lớp còn lại.
- Mọi độ đo trên test chỉ tính **một lần cuối**. Ngưỡng và checkpoint chọn trên validation.
