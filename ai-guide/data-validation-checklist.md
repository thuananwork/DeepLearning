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


## H. Kết quả quét dữ liệu 20/12/2026 (`results/runs/02-data-validation/`)

- 101.000 ảnh: 0 ảnh lỗi giải mã, 3 ảnh xám một kênh, ảnh nhỏ nhất 512x122. Cả 101 lớp đúng 750 train và 250 test.
- Ngoại lai độ sáng và tương phản: 2.638 ảnh bị đánh dấu (phân vị 1% mỗi lớp). Đã có 12 bảng ảnh mẫu để xem bằng mắt.
- Trùng y hệt (SHA-256): 8 nhóm. 6 nhóm trong train, 2 nhóm giữa train và test (churros, paella, cùng nhãn). **2 nhóm nhãn mâu thuẫn**: một tệp nằm ở omelette và pancakes, một tệp ở prime_rib và steak.
- Gần trùng (pHash 64 bit): khoảng cách 0 có 108 cặp (68 train-train, 4 test-test, 36 train-test); khoảng cách 8 trở xuống tổng 498 cặp. Khoảng cách lẻ luôn 0 cặp vì mọi mã đều có đúng 32 bit 1 (đặc điểm của pHash, không phải lỗi).
- Quan sát của Claude khi xem bảng: ở khoảng cách 0 hầu hết là cùng một bức ảnh (lệch nhẹ hoặc nén lại); ở khoảng cách 8 phần lớn là hai ảnh không liên quan. Ngưỡng cuối cùng do An chọn sau khi tự xem.
- Có ảnh không phải món ăn (ví dụ trang thực đơn trong lớp mussels).

**Đề xuất quy tắc xử lý (chờ An xác nhận trước khi áp dụng):**
1. Cặp trùng giữa train và test: bỏ bản **ở train**, giữ nguyên test (để test vẫn đúng tập công bố).
2. Nhóm trùng y hệt có nhãn mâu thuẫn: loại cả hai khỏi train (không biết nhãn nào đúng).
3. Cặp gần trùng dưới ngưỡng do An chọn: xử lý như trên. Trong train với nhau: giữ một bản, vì ảnh lặp trong train không làm hỏng điểm, chỉ lãng phí.
4. Ảnh không phải món ăn: loại khỏi train nếu hiển nhiên; ở test chỉ loại khi hiển nhiên không hợp lệ.
5. Mọi quyết định ghi vào tệp danh sách loại (tên tệp, lý do), không xoá ảnh gốc.

**Xem bảng gần trùng (21/12/2026):**
- Khoảng cách 0: 20/20 cặp là cùng một ảnh (An và Claude đều thấy).
- Khoảng cách 4: 15/16 cặp cùng ảnh (An và Claude khớp). Có một cặp khác lớp (french_fries 2214535 và hamburger 2214528) là cùng một bức ảnh có cả hai món: nhãn mơ hồ, ví dụ tốt cho phần phân tích lỗi.
- Khoảng cách 6: Claude đếm khoảng 8/20 cặp là cùng ảnh (An chưa xem).
- Khoảng cách 8: An thấy không có cặp nào; Claude thấy khoảng 2/20 (baklava 1979583 và 2186251; samosa 528024 và 529285), cần An xem lại.
- Hướng chọn ngưỡng: khoảng 4 trở xuống gần như toàn trùng thật. Ngưỡng cuối do An chốt.
- Số cặp đến khoảng cách 4: train-train 91, test-test 6, train-test 48.

**Xem nhãn mâu thuẫn và ngoại lai (21/12/2026, Claude xem):**
- Nhãn là **tên thư mục chứa ảnh**. omelette/2619753.jpg và pancakes/2619752.jpg là cùng một tệp (56.091 byte): ảnh có hai đĩa, trên là bánh pancake với sốt dâu rừng, dưới là trứng ốp-lết với khoai chiên, nên cả hai nhãn đều có phần đúng (nhãn mơ hồ vì ảnh có hai món).
- prime_rib/76271.jpg và steak/97656.jpg cũng là cùng một tệp (114.009 byte): miếng sườn nướng lớn có xương, giống prime_rib hơn, nhưng steak không phải vô lý. Nhãn mơ hồ giữa hai lớp gần nghĩa.
- Bảng ngoại lai (mỗi bảng 30 ảnh, chỉ xem bảng số 01): quá tối có 1 ảnh gần như đen (bread_pudding/444890.jpg) và vài ảnh tối vẫn nhận ra món; quá sáng có 1 ảnh không phải món ăn (mussels/3139903.jpg, trang thực đơn); tương phản thấp có 2 ảnh khó nhận ra món (baklava/3236360.jpg, baklava/3681797.jpg). Còn lại dùng được. Một ảnh có thể bị đánh dấu ở nhiều lý do (mussels/1525733, pho/2572556, hot_dog/707784...).
- Kết luận tạm: phần lớn ảnh bị đánh dấu ngoại lai vẫn dùng được; **không loại theo độ sáng một mình**, chỉ loại ảnh hỏng thấy rõ sau khi người duyệt.

## I. Quyết định chốt ngày 21/12/2026 (An đồng ý)

1. **Ngưỡng gần trùng:** khoảng cách pHash Hamming **≤ 4** (kèm trùng y hệt SHA-256). Lý do: qua mẫu An xem, tỉ lệ cặp thật sự trùng là 20/20 ở khoảng cách 0, 15/16 ở 4, 8/20 ở 6, khoảng 2/20 ở 8. Ngưỡng cao hơn sẽ loại nhầm nhiều ảnh bình thường.
2. Các cặp khoảng cách 6 giữa train và test: An **xem từng cặp** rồi quyết.
3. **Cặp trùng giữa train và test:** bỏ bản ở train, giữ nguyên test.
4. **Nhóm nhãn mâu thuẫn:** loại tất cả khỏi train.
5. **Ảnh ngoại lai:** không loại theo độ sáng. Chỉ loại ảnh hỏng thấy rõ sau khi An duyệt.
6. **Mở rộng của Claude (suy ra từ các luật trên, An cần biết):** (a) trùng trong train với nhau cùng nhãn: giữ một bản (bản có đường dẫn nhỏ nhất theo thứ tự chữ), bỏ các bản còn lại; (b) một cụm trùng trong train chứa nhiều nhãn khác nhau: loại cả cụm; (c) cặp trùng trong test với nhau: giữ nguyên test, chỉ báo cáo số lượng.
7. Danh sách loại bỏ chính thức lưu ở `data/splits/exclusions.csv` (có tên tệp, lớp, tập, lý do, ảnh bạn cặp, khoảng cách). Không xoá hay sửa `data/raw`.

## J. Kết quả Codex Task 04 (21/12/2026)
- Danh sách loại chính thức: `data/splits/exclusions.csv`, 139 ảnh train (48 trùng với test, 4 trùng y hệt khác nhãn, 2 thuộc cụm gần trùng khác nhãn, 85 trùng trong cụm train cùng nhãn). Train còn 75.611 ảnh (từ 75.750). Test giữ nguyên 25.250 ảnh.
- Test có 6 cặp trùng theo tiêu chí, giữ nguyên, chỉ báo cáo (`results/runs/03-exclusions/test_duplicate_pairs.csv`).
- 3 điều kiện kiểm tra sau áp dụng đều đạt.
- 13 cặp train-test khoảng cách 6 chờ An duyệt (`results/runs/03-exclusions/cap-khoang-cach-6.jpg/.csv`), chưa đưa vào danh sách loại.
- An duyệt 13 cặp khoảng cách 6 (21/12): cặp 1, 3, 4, 8 là cùng một ảnh (đều cùng lớp), còn lại không trùng (đều khác lớp). Đã thêm 4 ảnh train tương ứng vào `exclusions.csv` (lý do dup_with_test, distance 6, notes manual_review_d6). Danh sách loại chính thức: 143 ảnh, train còn 75.607. `report.md` của Codex vẫn ghi 139 / 75.611 (chưa cập nhật tay).

## K. Chia train/validation (Codex Task 05, 21/12/2026)
- Chia theo lớp, 10% mỗi lớp làm validation, round(), sắp xếp đường dẫn rồi xáo bằng random.Random(42). Kết quả: train 68.033, val 7.574, test 25.250 (giữ nguyên). File: `data/splits/train.csv, val.csv, test.csv, classes.txt`; script `Food101_CNN/data_check/09_make_split.py`; báo cáo `results/runs/04-split/report.md`. 7/7 kiểm tra đạt.

## L. Rà soát đối lập toàn dự án (23/12/2026)
Kết luận: dữ liệu và bản chia đạt, cho phép chuyển sang bước huấn luyện. Tự kiểm tra độc lập (không dùng báo cáo của Codex): train 68.033, val 7.574, test 25.250; không có giao nhau; train+val+143 loại đúng bằng train chính thức 75.750; test đúng bằng test chính thức; không có đường dẫn trùng trong từng tập; nhãn khớp thư mục và classes.txt; mỗi lớp train 665 đến 675, val 74 đến 75, test 250; mẫu 1.500 đường dẫn đều tồn tại.
Hạn chế phải ghi trong báo cáo (số cặp gần trùng còn lại sau khi chia, tính từ duplicates_near.csv):
- train-val: 5 cặp khoảng cách 6, 31 cặp khoảng cách 8. train-test: 9 cặp khoảng cách 6 (An duyệt đều không trùng), 114 cặp khoảng cách 8. val-test: 10 cặp khoảng cách 8. test-test: 6 cặp trùng (4 trùng y hệt, 2 khoảng cách 2), giữ nguyên.
- Theo tỉ lệ ước từ mẫu 20 cặp mỗi mức (khoảng 10% ở khoảng cách 8), còn khoảng 3 cặp trùng thật train-val và khoảng 11 cặp train-test. Mức ảnh hưởng rất nhỏ (dưới 0,05% test) nhưng không bằng 0.
- Ngưỡng 4 dựa trên mẫu nhỏ (16 đến 20 cặp mỗi mức) do một người xem. pHash không bắt được ảnh cùng món chụp khác góc hoặc cắt khác.
- Nhiễu nhãn của tập train Food-101 (cố ý) vẫn còn. Mới xem 3 trong 12 bảng ngoại lai; 4 ảnh nghi hỏng/không phải món ăn (bread_pudding/444890, mussels/3139903, baklava/3236360, baklava/3681797) chưa được An duyệt nên chưa loại.
Đã sửa: thêm .gitattributes (LF cho csv, py, md, txt), cập nhật README, thêm quy tắc khóa test vào codex-conventions.
