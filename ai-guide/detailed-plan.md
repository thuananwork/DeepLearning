# Kế hoạch chi tiết đồ án Mạng nơ-ron và Học sâu (Team 08)

> Lập ngày 13/12/2026. Hạn (cập nhật 22/12/2026 theo thông báo Classroom): **nộp slide thuyết trình lên Classroom trước 10/01/2027**, **nộp báo cáo đã chỉnh sửa lên cổng Viện sau đại học trước 01/02/2027**. Thông báo mới không nhắc nộp file Word lên Classroom, chờ xác nhận với cô (câu 12).
> Làm việc theo `mentor-rules.md`: Claude dạy từ số 0, không nhảy bước, kiểm tra hiểu sau mỗi bước.
> Mốc ngày theo tuần (Chủ nhật), có thể dịch chuyển nếu bài lab khác chiếm thời gian. Bài lab Module 3 (CNN) vẫn đang làm song song, nên nhóm cần chừa đệm.

## Giai đoạn 0: Chọn đề tài và đặt nền (13/12 đến 20/12)

| Bước | Việc | Phải hiểu để trả lời vấn đáp | Sản phẩm |
|---|---|---|---|
| 0.1 | Đọc `de-xuat-10-de-tai.md`, chọn 2 đề tài, bàn với bạn Thanh | Vì sao chọn đề tài này, vì sao deep learning hợp | Quyết định ghi lý do |
| 0.2 | Hỏi cô 2 câu: dùng AI viết báo cáo được đến đâu; ngày thuyết trình trước lớp; đề tài có quy mô vài chục nghìn mẫu bắt buộc không | | Câu trả lời của cô |
| 0.3 | Vào trang gốc bộ dữ liệu: đọc giấy phép, cách thu thập, số mẫu thật | Giới hạn phạm vi sử dụng của dữ liệu | Ghi chú nguồn gốc |
| 0.4 | Viết phạm vi đề tài (1 đoạn) và danh sách **non-goals** | Mình giải quyết gì và **không** giải quyết gì | Đoạn phạm vi |
| 0.5 | Học bài nền: "Deep learning khác machine learning thế nào, vì sao cần baseline" | Mô hình là gì, huấn luyện là gì, baseline là gì | Nhật ký học |
| 0.6 | Chuẩn bị môi trường (Colab hoặc Kaggle), đảm bảo chạy được GPU | | Notebook chạy được |

**Cổng kiểm tra giai đoạn 0:** An tự giải thích được bằng lời: "Đề tài làm gì, dữ liệu từ đâu, vì sao cần deep learning, có gì không làm".

## Giai đoạn 1: Dữ liệu (20/12 đến 27/12), phần 20% điểm và chiếm nhiều câu hỏi nhất

| Bước | Việc | Phải hiểu | Sản phẩm |
|---|---|---|---|
| 1.1 | Tải dữ liệu, đếm tổng số mẫu, so với số công bố | Vì sao số thật có thể khác số công bố | Bảng số lượng |
| 1.2 | Kiểm tra toàn vẹn: mẫu hỏng, mở không được, thiếu nhãn | Cách máy phát hiện lỗi | Danh sách và số lượng lỗi |
| 1.3 | Tìm mẫu trùng và gần trùng | Vì sao trùng giữa train và test làm điểm đẹp giả | Số mẫu trùng, cách xử lý |
| 1.4 | Phân bố lớp, mất cân bằng | Vì sao accuracy dễ đánh lừa khi mất cân bằng | Biểu đồ và tỷ lệ |
| 1.5 | Phân tích đặc trưng dữ liệu (ảnh: độ sáng, kích thước. Văn bản: độ dài, ký tự lạ) và tìm outlier | Outlier là gì, máy đánh dấu theo tiêu chí nào | Biểu đồ, danh sách outlier |
| 1.6 | **Người xem lại bằng mắt**: mẫu ngẫu nhiên từng lớp, toàn bộ outlier, mẫu để ước lượng nhãn sai | Vì sao máy kiểm chứng xong người vẫn phải kiểm lại | Bảng ghi: đã xem bao nhiêu, thấy gì, quyết định |
| 1.7 | **Chia train/val/test** trước khi làm mô hình, kiểm tra không rò rỉ, cố định seed | Vì sao chia trước, vì sao test chỉ chạm một lần | Bảng chia, mã chia, seed |
| 1.8 | Viết mục "Data validation" theo `data-validation-checklist.md` | | Nháp mục dữ liệu |

**Cổng kiểm tra giai đoạn 1:** An giải thích được từng biểu đồ trong phần dữ liệu và từng quyết định giữ hay loại mẫu.

## Giai đoạn 2: Baseline và mô hình deep learning (27/12 đến 03/01)

| Bước | Việc | Phải hiểu | Sản phẩm |
|---|---|---|---|
| 2.1 | **Khai báo độ đo và tiêu chí thành công trước** (viết ra file, ghi ngày) | Vì sao chọn các độ đo này, vì sao khai báo trước | Mục "Evaluation protocol" |
| 2.2 | Dựng baseline đơn giản (không deep learning, hoặc mô hình rất nhỏ) | Baseline cho mình biết điều gì | Kết quả baseline |
| 2.3 | Học nền lý thuyết của mô hình chọn: mạng nơ-ron, hàm mất mát, lan truyền ngược, gradient descent, (ảnh) tích chập và pooling, (văn bản) embedding hoặc transformer | Mỗi thành phần làm gì, **mỗi tham số để làm gì** | Nhật ký học |
| 2.4 | Dựng mô hình deep learning dùng kiến trúc có sẵn | Vì sao chọn kiến trúc này, nó nhận gì và cho ra gì | Mô hình chạy được |
| 2.5 | Huấn luyện, theo dõi đường cong loss và độ đo trên validation | Overfitting là gì, nhìn đường cong thấy gì | Biểu đồ huấn luyện |
| 2.6 | Chọn siêu tham số **trên validation** (không dùng test) | Siêu tham số khác tham số thế nào, vì sao không dùng test | Bảng thử nghiệm |
| 2.7 | Chạy nhiều seed (ít nhất 3) để xem độ dao động | Seed là gì, vì sao kết quả dao động | Bảng mean ± độ lệch |

**Cổng kiểm tra giai đoạn 2:** An nói được vì sao từng tham số lấy giá trị đó và nó ảnh hưởng thế nào.

## Giai đoạn 3: Đánh giá và kết luận (03/01 đến 07/01)

| Bước | Việc | Phải hiểu | Sản phẩm |
|---|---|---|---|
| 3.1 | **Chạm test set đúng một lần** để lấy kết quả cuối | Vì sao chỉ một lần | Bảng kết quả cuối |
| 3.2 | So sánh baseline và deep learning bằng nhiều độ đo (precision, recall, F1 từng lớp, confusion matrix...) | Mỗi độ đo trả lời câu hỏi gì | Bảng và biểu đồ |
| 3.3 | Thí nghiệm tách nguyên nhân (ablation): đổi một thứ, giữ mọi thứ khác | Vì sao chỉ đổi một thứ mỗi lần | Bảng ablation |
| 3.4 | Phân tích lỗi: xem các mẫu mô hình đoán sai, tìm quy luật | Mô hình sai vì dữ liệu hay vì mô hình | Danh sách lỗi và nhận xét |
| 3.5 | Rút kết luận thực tế: lợi, hại, hạn chế, điểm cần tinh chỉnh, hướng phát triển | "Deep learning có xứng đáng ở đây không?" | Nháp mục kết luận |

**Cổng kiểm tra giai đoạn 3:** An trả lời được 5 câu: kết quả ra sao, vì sao ra vậy, điểm yếu ở đâu, phải chỉnh gì, nếu làm tiếp thì làm gì.

## Giai đoạn 4: Slide, Word, luyện vấn đáp (07/01 đến 10/01)

- Làm slide theo các phần của báo cáo (vấn đề, dữ liệu, phương pháp, đánh giá, kết luận).
- Làm file Word tóm tắt, tự viết bằng lời của nhóm.
- Luyện vấn đáp: Claude đóng vai discussant hỏi, An trả lời. Xem danh sách câu hỏi mẫu bên dưới.
- **Nộp slide lên Classroom trước 10/01/2027.** Báo cáo Word vẫn phải xong để thuyết trình và vấn đáp (có thể phải nộp kèm, chờ cô xác nhận).

## Giai đoạn 5: Chỉnh sửa và nộp báo cáo (10/01 đến 01/02)

- Ghi lại yêu cầu chỉnh sửa của cô, chia việc.
- Viết báo cáo bản chốt: trang bìa (nhóm, tên, MSSV, ngày, bảng đóng góp, **khai báo công cụ AI**), abstract ≤150 từ, 6 phần, phụ lục chứa code.
- Rà soát: mỗi khẳng định chính trỏ tới một hình hoặc bảng; không để source trong thân bài nếu cô yêu cầu, đặt ở phụ lục.
- **Nộp cổng Viện sau đại học trước 01/02/2027**, nên nộp sớm vài ngày để dự phòng lỗi hệ thống.

## Câu hỏi vấn đáp mẫu (luyện dần theo từng giai đoạn)
1. Đề tài giải quyết bài toán gì, vì sao dùng deep learning?
2. Dữ liệu lấy ở đâu, giới hạn sử dụng là gì, bạn kiểm chứng thế nào?
3. Chia train/val/test ra sao, vì sao chia như vậy, làm sao biết không rò rỉ?
4. Baseline là gì, vì sao chọn nó, deep learning hơn bao nhiêu?
5. Tham số X dùng để làm gì, vì sao chọn giá trị Y, đổi đi thì sao?
6. Mô hình hoạt động thế nào từ đầu vào đến đầu ra?
7. Vì sao dùng các độ đo này mà không chỉ accuracy?
8. Mô hình sai ở đâu, vì sao?
9. Kết quả này có đáng tin không, nếu đổi seed thì sao?
10. Nếu làm tiếp, bạn sẽ chỉnh gì và phát triển hướng nào?
11. **Ngưỡng (threshold), cô hỏi 20/12/2026:** sau khi huấn luyện, ngưỡng là bao nhiêu? Giả sử lớp cuối chỉ có một đầu ra, là xác suất để quan sát x thuộc lớp y=1. Từ xác suất đó muốn ra quyết định thì phải có ngưỡng. Vậy ngưỡng bằng bao nhiêu và vì sao?
    - Cách xử lý: **không đưa đáp án sẵn.** Dạy ở Bài 11 (độ đo), theo từng bước: xác suất khác nhãn ra sao, ngưỡng làm gì, vì sao 0,5 không phải lúc nào cũng đúng, ngưỡng đổi thì precision và recall đổi thế nào, chọn ngưỡng trên **validation** (không bao giờ trên test).
    - Cô còn nói: đôi khi cần **chỉnh ngưỡng để false negative thấp xuống** (An chưa hiểu). Phải dạy: false negative là gì, hạ ngưỡng thì false negative và false positive thay đổi ra sao, khi nào bài toán cần như vậy, cái giá phải trả.
    - An phải tự trả lời trước, Claude chỉ sửa. Sau đó phải liên hệ với bài của nhóm: Food-101 có 101 lớp, đầu ra là 101 xác suất (softmax), lấy lớp lớn nhất (top-1) hoặc 5 lớp lớn nhất (top-5). Trường hợp này "ngưỡng" nằm ở đâu, có cần không, vì sao? An phải giải thích được cả hai trường hợp (một đầu ra và nhiều lớp).
12. **Dữ liệu ngoài các lớp đã train (cô hỏi 20/12/2026):** nếu có ảnh không thuộc 101 lớp (không phải món ăn, hoặc món khác) thì mô hình làm gì, nhóm xử lý thế nào, vì sao loại hay không loại?
    - Dạy ở Bài 03 (kiểm chứng dữ liệu, phần loại ảnh) và Bài 11 (ngưỡng độ tin cậy). Xem `data-validation-checklist.md` mục G. An phải giải thích được vì sao softmax luôn ép ảnh lạ vào một lớp, vì sao không dùng kết quả mô hình để loại ảnh trong test.
13. **Đường ROC (cô nói 20/12/2026, có slide "ROC Curve"):** sau khi huấn luyện, vẽ đường cong đúng dương (True Positive) theo sai dương (False Positive). Đường nằm càng cao về góc trên bên trái thì mô hình càng tốt. Đường chéo là đoán ngẫu nhiên, mô hình nằm dưới đường chéo là tệ hơn đoán bừa.
    - Dạy ở Bài 11, **sau** phần ngưỡng: mỗi điểm trên đường ROC là một ngưỡng. An phải giải thích được vì sao, hai điểm góc (0,0) và (1,1) ứng với "tuyên bố tất cả là âm / tất cả là dương", góc (0,1) là lý tưởng, AUC là gì.
    - Với 101 lớp: ROC là của bài toán hai lớp, nên vẽ kiểu **một lớp so với phần còn lại** cho từng lớp rồi lấy trung bình (macro), và vẽ riêng vài lớp tiêu biểu. Lưu ý ROC dễ trông "quá đẹp" khi lớp âm quá nhiều (một món so với 100 món còn lại); phải biết vì sao và biết đường precision-recall là lựa chọn khác.
    - Tính trên validation khi chọn ngưỡng; báo cáo trên test chỉ một lần cuối.

## Nhật ký học
Sau mỗi buổi, ghi vào `learning-log.md`: ngày, học gì, hiểu chắc gì, chưa chắc gì, việc tiếp theo.

---

## Cập nhật 13/12/2026: đề tài đã chốt là phân loại ảnh món ăn bằng CNN (Food-101)

- **Giai đoạn 0** đã xong phần chọn đề tài (bước 0.1). Còn lại: bước 0.2 (hỏi cô), 0.3 (đọc giấy phép dữ liệu, xem `topic-food101.md`), 0.4 (viết phạm vi và non-goals), 0.5, 0.6.
- Các bước trong Giai đoạn 1 đến 3 áp dụng cho Food-101 theo `topic-food101.md`, mục "Kiểm chứng dữ liệu" và mục "Phần lõi".
- Phần mô tả của nhóm có nhiều thành phần (HOG + SVM, CNN tự xây, ResNet-50, EfficientNet, ViT, Grad-CAM, demo web). Phải chốt **phần lõi** và **phần tùy chọn** trước khi bắt đầu huấn luyện, vì cô chấm khả năng hiểu chứ không chấm độ hoàn thiện sản phẩm.

---

## Cập nhật 14/12/2026: luật về train, validation, test và chọn checkpoint

Cô đã cho sẵn tập train và tập test riêng. **Test tuyệt đối không được dùng trong quá trình huấn luyện.** Tập validation tách từ train.

Điều chỉnh các bước trong kế hoạch:

| Bước | Điều chỉnh |
|---|---|
| 1.7 Chia tập | Giữ nguyên tập test do cô/bộ dữ liệu cho, không chạm. Tách validation từ train (phân tầng theo lớp, cố định seed). Các ảnh trùng và gần trùng phải nằm cùng một tập. Thống kê chuẩn hoá (trung bình, độ lệch chuẩn của ảnh) chỉ tính trên train |
| 2.1 Khai báo độ đo | Thêm: **độ đo dùng để chọn checkpoint** (trên validation) và lý do chọn |
| 2.4 Dựng mô hình | Được thiết kế **nhiều kiến trúc**, nhưng báo cáo **một kiến trúc chính** kèm lý do |
| 2.5 Huấn luyện | Sau mỗi epoch đo trên validation, **lưu checkpoint tốt nhất theo validation**. Không đo test |
| 2.6 Chọn siêu tham số | Mọi so sánh (ví dụ có và không có BatchNorm, có và không augmentation) đều chạy **trên validation**, giữ mọi thứ khác không đổi |
| 3.1 Chạm test | Một lần duy nhất, với kiến trúc và checkpoint đã chốt từ validation |
| 3.3 Ablation | Cũng thực hiện trên validation. Test chỉ dùng cho kết quả cuối |

**Câu tự kiểm tra:** "Dòng code này dùng dữ liệu nào? Có lọt test vào không?" Hỏi mỗi khi viết một bước mới.

---

## Cập nhật 14/12/2026: mốc mới sau khi cô trả lời

- **Slide nộp Classroom trước 10/01/2027.** Báo cáo đầy đủ (Word, An tự viết) vẫn viết xong trước ngày này vì cô hỏi theo báo cáo; có phải nộp Word lên Classroom hay không thì chờ cô xác nhận.
- **Thuyết trình ngày 17/01/2027.**
- Sau khi cô chấm, chỉnh sửa và nộp bản chốt cổng Viện trước 01/02/2027.

### Hệ quả: viết báo cáo song song, mỗi giai đoạn xong thì viết phần tương ứng

| Giai đoạn | Thí nghiệm xong thì viết ngay phần báo cáo |
|---|---|
| 0 (đến 20/12) | Mục 1 Đặt vấn đề và phạm vi (nháp) |
| 1 (20/12 đến 27/12) | Mục 3 Chuẩn bị dữ liệu, kể cả "Data validation" |
| 2 (27/12 đến 03/01) | Mục 4 Phương pháp, kể cả khai báo độ đo; mục 2 Tổng quan tài liệu |
| 3 (03/01 đến 07/01) | Mục 5 Kết quả, mục 6 Kết luận |
| 4 (07/01 đến 10/01) | Rà soát, trang bìa, abstract, phụ lục, làm slide, **nộp slide Classroom** |
| 10/01 đến 17/01 | Luyện vấn đáp (Claude đóng vai discussant), **thuyết trình 17/01** |
| 17/01 đến 01/02 | Chỉnh sửa theo cô, **nộp cổng Viện** |

Dàn ý từng phần: xem `report-outline.md`.

## Cập nhật 20/12/2026: quy trình hai máy

**Hai máy:**
- **Laptop (không GPU):** viết và sửa code, kiểm chứng dữ liệu, chia tập, HOG+SVM, đọc kết quả, viết báo cáo, chạy demo bằng CPU, trình bày cuối cùng.
- **Máy train (máy bàn có GPU của em trai):** chỉ huấn luyện và đánh giá các mô hình deep learning.

**Quy trình một vòng:**
1. Laptop: viết code, thử chạy nhanh với rất ít dữ liệu (vài chục ảnh, 1 epoch) để chắc code không lỗi, rồi đẩy lên GitHub (repo private).
2. Máy train: clone về, tạo môi trường, tải Food-101 bằng torchvision, chạy lệnh huấn luyện ghi trong tệp cấu hình.
3. Máy train: gom kết quả của mỗi lần chạy vào một thư mục `results/runs/<tên>/` (cấu hình, seed, log, file số liệu, hình, checkpoint tốt nhất), nén lại.
4. Gửi về laptop (Google Drive, USB, hoặc đẩy lên GitHub nếu file nhỏ). Checkpoint lớn không đẩy lên GitHub.
5. An dán tóm tắt cho Claude. Claude đọc, giải thích, đề xuất bước tiếp.

**Những thứ cần có để chạy trơn tru (sẽ làm ở giai đoạn 1 và 2):**
- Một tệp hướng dẫn ngắn cho máy train: cài môi trường và lệnh chạy từng thí nghiệm.
- `requirements` cho máy train (có GPU) và cho laptop (chỉ CPU).
- Một lệnh duy nhất cho mỗi thí nghiệm, đọc cấu hình từ tệp, có seed.
- Lưu checkpoint theo từng epoch và checkpoint tốt nhất trên validation, có thể chạy tiếp nếu bị ngắt.
- Danh sách tách train/validation/test lưu thành tệp trong repo để hai máy dùng đúng cùng một cách chia.

**Việc cần xác nhận với em trai An:** GPU nào và bao nhiêu VRAM, Python đã cài chưa, còn trống bao nhiêu ổ đĩa (cần ít nhất khoảng 20 GB), có chạy được máy qua đêm không, có tải được dữ liệu 5 GB không.
**Ảnh hưởng đến phạm vi:** số lớp và loại mô hình sẽ chốt sau khi biết GPU và đo thời gian một epoch thật.

## Máy train (cập nhật 20/12/2026)
- Máy bàn của em trai An: **NVIDIA GeForce RTX 3070, 8 GB VRAM** (nvidia-smi báo driver 617.42, CUDA 13.4). Windows, dùng chung card cho màn hình (khoảng 0,6 GB đang bị chiếm).
- RAM khoảng 31,8 GiB. CPU Intel Core i5-14400F (10 nhân). Ổ C trống khoảng 115 GiB, ổ D trống khoảng 194 GiB. Python 3.12.10 (bản duy nhất, đường dẫn `C:\Users\Admin\AppData\Local\Programs\Python\Python312`).
- Đã xác nhận 20/12: Git đã cài, máy chạy qua đêm được, em cho mượn khoảng 2 tuần (27/12 đến 10/01).
- Dự kiến (chưa đo, phải đo một epoch thật mới chốt): ResNet-50 hoặc EfficientNet fine-tune ở 224x224 với mixed precision và batch 32 đến 64 vừa 8 GB; ViT cỡ nhỏ fine-tune được nhưng phải giảm batch. Mục tiêu giữ **cả 101 lớp**, nếu quá chậm thì giảm xuống 30 lớp.
- Khi huấn luyện: đóng bớt ứng dụng nặng (hình nền động, trình duyệt) để giải phóng VRAM.

## Kế hoạch từ 23/12/2026 (sau rà soát đối lập)
1. 23/12: push .gitattributes và README; An duyệt 4 ảnh ngoại lai; tạo token GitHub giới hạn một repo, hạn 14 đến 30 ngày; clone về máy desktop (D:\DeepLearning).
2. 23 đến 24/12: Codex Task 06 trên desktop: môi trường CUDA, tải Food-101, kiểm tra kích thước file khớp laptop, benchmark dataloader và ResNet-50 (đo giây mỗi epoch), quyết định 101 hay 30 lớp.
3. 24 đến 26/12: An đọc Bài 05 trả lời 6 câu, trả nợ câu 4 Bài 04. Chạy HOG + SVM trên desktop (10 nhân). Song song học Bài 06 (neural network, loss, gradient) rồi Bài 07 (CNN).
4. 27/12 đến 03/01: CNN tự xây, transfer learning (ResNet-50 hoặc EfficientNet), ViT nhẹ. Mỗi mô hình: chọn trên validation, ghi bảng so sánh. Test không đụng.
5. 03 đến 07/01: chốt mô hình, chạy test một lần, ROC/AUC/threshold, Grad-CAM, phân tích món nhầm.
6. 07 đến 10/01: slide, hoàn thiện báo cáo Word (An tự viết), nộp slide Classroom. 10 đến 17/01 luyện vấn đáp, thuyết trình 17/01. Chỉnh sửa và nộp cổng Viện trước 01/02.
Rủi ro lớn nhất: chạy thí nghiệm nhanh hơn việc hiểu. Quy tắc: mỗi thí nghiệm lớn phải sau bài học tương ứng và An trả lời được câu kiểm tra.

## Kết quả Task 06 trên máy desktop (23/12/2026)
- Môi trường: RTX 3070 8 GB, Python 3.12.10, torch 2.10.0+cu128, torchvision 0.25.0+cu128, CUDA dùng được. Food-101 đủ 101.000 ảnh, kích thước byte từng file khớp laptop (0 sai lệch), ba CSV chia tập đủ đường dẫn. Tải mất khoảng 27 phút, cả task 38 phút 32 giây.
- Đọc dữ liệu: 456 ảnh/giây (4 worker), 1.485 (8), 1.597 (10).
- ResNet-50 (AMP fp16, channels_last): 56,7 ảnh/giây ở batch 32 và 53,3 ở batch 64, ước tính 20 phút mỗi epoch.
- Nghi vấn (rà soát đối lập): con số GPU thấp bất thường so với card này (thường vài trăm ảnh/giây) và batch 64 chậm hơn batch 32. Chưa quyết định giảm số lớp. Chạy Task 07 chẩn đoán (xung nhịp GPU, công suất, nhiệt độ, tiến trình khác, so các cấu hình) rồi mới quyết.
- Quản lý file: code và kết quả của Task 06 nằm ở máy desktop (Food101_CNN/benchmark, results/runs/05-gpu-benchmark, tools/requirements-gpu.txt), phải chép về laptop rồi commit từ laptop. Máy desktop không có tài khoản GitHub của An.

## Kết quả Task 06 trên desktop RTX 3070 (23/12/2026, đọc từ báo cáo Codex)
- Đạt: Python 3.12.10, torch 2.10.0+cu128, torchvision 0.25.0+cu128, GPU hoạt động (fp16 và bf16 đều chạy). Food-101 tải đủ 101.000 ảnh, MD5 tệp nén 85eeb15f3717b99a5da872d97d918f87 đạt, 0 sai lệch kích thước so với laptop, 3 CSV chia tập đủ đường dẫn. Đọc ảnh 10 worker: 1.597 ảnh/giây (CPU không phải nút cổ chai). VRAM ResNet-50 batch 64: 2,9 GiB (còn dư).
- Bất thường chưa chấp nhận: ResNet-50 chỉ 56,7 ảnh/giây (batch 32) và 53,3 (batch 64) dù đã dùng AMP, ước 20 phút mỗi epoch. Nguồn đo công khai (Puget Systems, TensorFlow, fp32) cho RTX 3070 khoảng 258 ảnh/giây. Nghi ngờ GPU bị hạ xung, có tiến trình khác dùng GPU, gói điện năng, hoặc AMP không hiệu quả. Chưa quyết định số lớp cho tới khi chạy Task 07 (chẩn đoán).
- Quy trình: máy desktop chỉ chạy, không có tài khoản GitHub của An. Code và kết quả tạo ở desktop được nén bằng tar, chép về laptop (USB, Zalo hoặc Drive), giải nén vào gốc repo, commit và push từ laptop. Codex trên desktop chạy bằng Codex CLI.

## Kết quả Task 07 chẩn đoán GPU (23/12/2026, từ tóm tắt Codex)
- Nguyên nhân chậm: dùng channels_last. ResNet-50, AMP float16, batch 64: có channels_last 54,53 ảnh/giây; bỏ channels_last 488,68 ảnh/giây (nhanh 8,96 lần). cudnn.benchmark bật hay tắt gần như không đổi. Hai lượt chậm không bị hạ xung (GPU 99%, xung 1.935 đến 1.950 MHz, không có cờ hạ xung nhiệt hay công suất). Chưa biết phép toán hay thư viện cụ thể gây chậm.
- Hệ quả: ước tính ResNet-50 khoảng 68.033 / 488,68 = 139 giây mỗi epoch (khoảng 2,3 phút, chưa gồm validation và lưu), đạt mốc dưới 6 phút nên có thể giữ đủ 101 lớp. Quyết định này vẫn phải kiểm lại bằng đo một epoch thật.
- Quy tắc mới cho máy desktop (torch 2.10.0+cu128): KHÔNG dùng channels_last. Các mô hình khác (EfficientNet, ViT) cần đo lại tốc độ trước khi chạy dài.
