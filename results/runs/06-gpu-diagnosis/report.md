# Nhiệm vụ 07 — Chẩn đoán hiệu năng RTX 3070

Thời điểm báo cáo: 2026-12-23T02:27:48.550853+07:00. Seed (số khởi tạo bộ sinh ngẫu nhiên): **42**.

Chỉ dùng tensor (mảng số nhiều chiều) ngẫu nhiên trên GPU. Không mở tập dữ liệu, không lưu mô hình.

## Cách đọc số đo

SM là cụm tính toán trên GPU; MHz là triệu chu kỳ/giây. TFLOPS là nghìn tỷ phép toán số thực/giây, tính bằng 2 × 4096³ × 50 / tổng số giây / 10¹². Ảnh/giây = batch × số bước / tổng số giây; batch là số ảnh giả xử lý trong một bước.

float32, float16 và bfloat16 là các định dạng số thực 32 hoặc 16 bit. TF32 là chế độ tính nhân ma trận với độ chính xác phần định trị thấp hơn float32; cờ cho phép không chứng minh mọi phép toán đã dùng TF32. AMP là cơ chế tự chọn độ chính xác hỗn hợp, ở đây dùng float16 cho các phép toán phù hợp. channels_last là cách bố trí bộ nhớ để chiều kênh màu nằm cuối. cuDNN là thư viện tích chập của NVIDIA; benchmark=True cho phép thử chọn thuật toán theo kích thước đầu vào.

Mỗi lượt làm nóng đúng 10 bước rồi mới đo. CUDA (nền tảng tính toán NVIDIA) được đồng bộ trước/sau khoảng đo; thời gian đo bằng đồng hồ máy chủ nên bao gồm cả chi phí phát lệnh và SGD, bộ tối ưu cập nhật trọng số. Dữ liệu và nhãn đã nằm trên GPU. Forward dùng model.eval() và tắt tính đạo hàm; train dùng model.train(). CrossEntropyLoss đo sai lệch dự đoán lớp; GradScaler nhân độ lớn hàm mất mát để giảm nguy cơ số quá nhỏ khi dùng float16.

## Môi trường và trạng thái lúc nghỉ

- GPU: NVIDIA GeForce RTX 3070; driver: 617.42; P-state: P8 (trạng thái hiệu năng).
- Xung SM: 210 MHz / 2100 MHz; bộ nhớ: 405 MHz / 7001 MHz.
- Công suất: 10.25 W / 220.00 W; nhiệt độ: 44 °C; GPU dùng: 11 %.
- VRAM (bộ nhớ GPU) dùng: 621 MiB; PCIe (đường kết nối GPU): thế hệ 1, độ rộng x16.
- Gói điện năng Windows, nguyên văn: `Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Balanced)`.
- Python: 3.12.10 (tags/v3.12.10:0cc8128, Apr  8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]; torch: 2.10.0+cu128; torchvision: 0.25.0+cu128; CUDA runtime: 12.8; cuDNN: 91002.
- Số luồng PyTorch: 4; cudnn.allow_tf32: True; matmul.allow_tf32 mặc định: False.
- Nguyên văn lệnh GPU kèm toàn bộ tiến trình: [idle-nvidia-smi.txt](idle-nvidia-smi.txt). Bản ghi CPU ban đầu: [idle-top15-cpu.txt](idle-top15-cpu.txt). CPU% được chuẩn hóa theo toàn máy; giới hạn quyền đọc tiến trình được giải thích bên dưới.

## Kết quả

Trung vị chỉ dùng mẫu nvidia-smi có timestamp nằm trong khoảng đo, tần suất 1 giây/lần. Mẫu làm nóng được giữ trong CSV thô nhưng bị loại khỏi bảng. N/A nghĩa là không có số đo khả dụng. Phép đo rất ngắn có ít mẫu, không dùng để suy ra diễn biến dài hạn. Đặc biệt, power.draw của GPU Ampere là trung bình khoảng 1 giây theo help tại máy; utilization cũng có cửa sổ lấy mẫu. Vì vậy timestamp trong khoảng đo vẫn có thể chứa ảnh hưởng của đoạn chờ trước đó: 2% ở các lượt ma trận 0,17–0,59 giây không chứng minh GPU chỉ làm việc 2%. Tỷ lệ xung so với clocks.max.sm do driver báo, không phải tỷ lệ bắt buộc đạt được trong mọi tải.

Mục (a) nêu 4 cấu hình nhưng yêu cầu 5 lượt. Lượt bổ sung dùng float32 với TF32 mặc định (False tại máy này); tổng vẫn đúng 10 lượt. Đây cũng là một lượt lặp float32 False, không phải cấu hình khác. Trong (b), cuDNN benchmark=False; (d), (e) dùng benchmark=True; (e) dùng bố trí contiguous (bộ nhớ liên tiếp theo thứ tự N,C,H,W). Float32 ở (e) nghĩa là tắt AMP; cudnn.allow_tf32 vẫn giữ mặc định True, nên không gọi đây là phép đo float32 nghiêm ngặt cho mọi phép tích chập.

| Phép đo | TF32 matmul | Kết quả | Giây | SM trung vị / max MHz (%) | W trung vị / giới hạn (%) | °C trung vị | GPU % trung vị | Mẫu | Lý do xuất hiện |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| float32 TF32 mặc định | False | 11.66 TFLOPS | 0.589 | 1725.0 / 2100 MHz (82.1%) | 59.34 / 220.00 W (27.0%) | 46.0 | 2.0 | 1 | Không ghi nhận |
| float32 TF32=True | True | 20.00 TFLOPS | 0.344 | 1905.0 / 2100 MHz (90.7%) | 105.75 / 220.00 W (48.1%) | 48.0 | 2.0 | 1 | Không ghi nhận |
| float32 TF32=False | False | 11.68 TFLOPS | 0.588 | 1965.0 / 2100 MHz (93.6%) | 120.11 / 220.00 W (54.6%) | 49.0 | 2.0 | 1 | board_limit (1/1), reliability (1/1) |
| float16 | False | 40.36 TFLOPS | 0.170 | 1965.0 / 2100 MHz (93.6%) | 81.05 / 220.00 W (36.8%) | 49.0 | 2.0 | 1 | board_limit (1/1), reliability (1/1) |
| bfloat16 | False | 40.64 TFLOPS | 0.169 | 1965.0 / 2100 MHz (93.6%) | 61.32 / 220.00 W (27.9%) | 49.0 | 2.0 | 1 | board_limit (1/1), reliability (1/1) |
| Forward AMP, channels_last, B64 | False | 1743.23 ảnh/s | 1.836 | 1957.5 / 2100 MHz (93.2%) | 137.23 / 220.00 W (62.4%) | 54.5 | 51.0 | 2 | sw_power_cap (2/2), sw_thermal_slowdown (1/2), board_limit (2/2), reliability (2/2) |
| Train AMP, channels_last, benchmark=False, B64 | False | 54.40 ảnh/s | 35.291 | 1950.0 / 2100 MHz (92.9%) | 156.59 / 220.00 W (71.2%) | 60.0 | 99.0 | 35 | board_limit (33/35), reliability (35/35) |
| Train AMP, channels_last, benchmark=True, B64 | False | 54.53 ảnh/s | 35.212 | 1935.0 / 2100 MHz (92.1%) | 159.40 / 220.00 W (72.5%) | 64.0 | 99.0 | 35 | reliability (35/35) |
| Train AMP, contiguous, benchmark=True, B64 | False | 488.68 ảnh/s | 3.929 | 1927.5 / 2100 MHz (91.8%) | 192.04 / 220.00 W (87.3%) | 66.0 | 99.0 | 4 | sw_power_cap (4/4), sw_thermal_slowdown (1/4), board_limit (1/4), reliability (1/4) |
| Train float32, contiguous, benchmark=True, B32 | False | 258.26 ảnh/s | 3.717 | 1920.0 / 2100 MHz (91.4%) | 201.56 / 220.00 W (91.6%) | 67.0 | 100.0 | 4 | sw_power_cap (4/4), reliability (4/4) |

Các cột GPU dùng đúng tên do `nvidia-smi --help-query-gpu` tại máy này cung cấp; các trường lý do riêng được ghi cạnh mặt nạ active để tránh đoán ý nghĩa bit. Định nghĩa nguyên văn nằm trong [nvidia-smi-help-query-gpu.txt](nvidia-smi-help-query-gpu.txt).

## Kết luận theo số đo

**Bằng chứng mạnh nhất:** giữ ResNet-50, 101 lớp, ảnh giả 224×224, batch 64, AMP float16, SGD, 10 bước làm nóng, 30 bước đo và benchmark=True; đổi từ channels_last sang contiguous làm tốc độ tăng từ **54.53 lên 488.68 ảnh/giây**, tương đương **8.96 lần**. Đây là sự khác biệt trực tiếp đo được trên cùng máy, không cần viện dẫn mức tốc độ phổ thông từ máy khác.

### Nguyên nhân được số đo ủng hộ

- Đường thực thi huấn luyện AMP khi dùng channels_last trong môi trường hiện tại là yếu tố trực tiếp gắn với mức chậm. Hai lượt c1/c2 tái hiện khoảng 54 ảnh/giây, gần 53,33 ảnh/giây ở batch 64 trong [model.json của Nhiệm vụ 06](../05-gpu-benchmark/model.json). Mốc 56,68 trước đó thuộc batch 32, không ghép thành so sánh cùng batch. Kết luận chỉ áp dụng cấu hình/máy đã đo, không khái quát channels_last luôn chậm.
- Lan truyền xuôi dùng channels_last đạt 1743.23 ảnh/giây. Điều này thu hẹp vấn đề về đường huấn luyện, vốn thêm tính đạo hàm, trạng thái train của BatchNorm (lớp chuẩn hóa đặc trưng theo lô) và cập nhật SGD. Chưa tách thời gian từng phần nên chưa khẳng định riêng lan truyền ngược hoặc một phép tích chập cụ thể là thủ phạm.

### Các cách giải thích không phù hợp cho mức chậm khoảng 54 ảnh/giây

- Đọc/giải mã ảnh, augmentation (biến đổi ảnh ngẫu nhiên) và sao chép CPU→GPU trong vòng đo: không có các thao tác này ở cả c1/c2 và mã đo mô hình của lần trước. Dữ liệu/nhãn đã nằm trên GPU trước làm nóng.
- Chỉ do chưa bật cuDNN benchmark: c1=54.40, c2=54.53 ảnh/giây, chênh 0.22% trong hai lượt ngắn. Không có cải thiện lớn; chưa coi mức chênh nhỏ này có ý nghĩa thống kê.
- GPU không được sử dụng, bị giữ ở xung nghỉ, hoặc hạ xung do nhiệt/công suất kéo dài là lời giải chính cho c1/c2: cả hai dùng GPU trung vị 99%, P2, SM 1935–1950 MHz, tương đương khoảng 92–93% mức max 2100 MHz. Công suất trung vị 156,59–159,40 W so với giới hạn 220 W; nhiệt độ trung vị 60–64 °C, cao nhất 65 °C. Không có sw_power_cap, sw_thermal_slowdown, hw_slowdown, hw_thermal_slowdown hay hw_power_brake_slowdown trong mẫu đo c1/c2. Không loại được sự kiện ngắn hơn chu kỳ lấy mẫu 1 giây.
- Thiếu VRAM làm lượt đo này không chạy được: cả 10 lượt hoàn tất, không có lỗi hết bộ nhớ. c1/c2 dùng bộ nhớ tensor đỉnh khoảng 2,93 GiB. Đây không phải phép đo phân trang VRAM, nên không kết luận về mọi hành vi bộ nhớ của Windows.

### Lý do hạ xung đã xuất hiện và điều chưa kết luận được

- Driver báo `board_limit` (giới hạn điện áp cấp bo mạch) và `reliability` (giảm xung để bảo đảm tuổi thọ dự kiến) ở nhiều lượt. Riêng c1 có board_limit 33/35 mẫu và reliability 35/35; c2 chỉ reliability 35/35. Tốc độ c1/c2 gần như bằng nhau và SM không giảm nhiều; chưa có bằng chứng các cờ này gây chậm gần 9 lần. Tên reliability không phải kết luận GPU bị hỏng.
- `sw_power_cap` xuất hiện ở forward, d và e; `sw_thermal_slowdown` xuất hiện 1 mẫu ở forward và 1 mẫu ở d. Ghi nhận nguyên trạng dù nhiệt độ/công suất lấy mẫu không chạm mức trực giác mong đợi; không tự diễn giải thành lỗi cảm biến hoặc sự cố nguồn. Tín hiệu có thể khác cửa sổ với công suất trung bình; số đo này chưa giải thích được nguồn gốc từng sự kiện. Chúng không xuất hiện trong hai lượt chậm c1/c2.
- Gói điện năng là Balanced. Không thử gói khác, không đo trước/sau việc đổi cấu hình nên không khẳng định Balanced gây chậm hoặc đổi gói sẽ cải thiện. Không thay đổi cấu hình Windows/GPU.
- Có 7 tiến trình khác trong bảng GPU lúc nghỉ: WindowsTerminal.exe (PID 5808), StartMenuExperienceHost.exe (6724), explorer.exe (8332), ShellHost.exe (8412), CrossDeviceResume.exe (8532), SearchHost.exe (8836), TextInputHost.exe (14168). GPU nghỉ dùng 621 MiB và 11%. Các ảnh chụp trước mỗi lượt có trong `<id>-before-nvidia-smi.txt`; chúng còn ghi tiến trình Python chẩn đoán. Không có mức sử dụng tính toán theo từng tiến trình, nên chưa định lượng được ảnh hưởng của các ứng dụng khác và không loại hoàn toàn tranh chấp tài nguyên.
- Chưa định danh được thuật toán cuDNN, phép chuyển bố trí bộ nhớ hoặc kernel (hàm tính toán chạy trên GPU) gây tốn thời gian. Cần hồ sơ thời gian từng phép toán nếu mở nhiệm vụ tiếp; bộ đo hiện tại không chứng minh lỗi của một phiên bản PyTorch, cuDNN, driver hoặc phần cứng cụ thể.
- Float32 không AMP, batch 32, contiguous đạt 258.26 ảnh/giây. Vì khác cả batch và độ chính xác với d, không dùng hai số này để suy ra riêng tác dụng của AMP. Mỗi cấu hình chỉ đo một lượt ngắn; chưa có khoảng tin cậy hoặc hiệu năng dài hạn.

## Bản ghi bổ sung và giới hạn bảng CPU

Trong lần chạy này, bảng CPU ban đầu bị lỗi làm tròn: PowerShell chọn overload số nguyên của `Math.Max(0, delta)` nên nhiều delta dưới một giây thành 0. Một số tiến trình hệ thống không cho đọc bộ đếm còn bị coi như 0. Bản gốc được giữ nguyên để kiểm tra, **không dùng bảng đó làm bằng chứng CPU nhàn rỗi**. Mã đã sửa thành `Math.Max(0.0, delta)` và bỏ tiến trình có bộ đếm không đọc được.

Sau khi loạt GPU kết thúc, đã lấy bảng thay thế lúc GPU trở về P8: [post-benchmark-idle-top15-cpu.txt](post-benchmark-idle-top15-cpu.txt), kèm [ảnh chụp GPU lúc đo bổ sung](post-benchmark-idle-nvidia-smi.txt). Đây là trạng thái lúc nghỉ **sau benchmark**, không thể khôi phục chính xác CPU tại thời điểm trước benchmark. Bảng chỉ xếp 15 tiến trình có bộ đếm đọc được ở cả hai mẫu cách nhau khoảng 1 giây; tiến trình được bảo vệ hoặc mới xuất hiện có thể bị loại. Không dùng bảng bổ sung để quy kết mức tải CPU trong các lượt GPU trước đó. Đây là phần chưa thu được đúng thời điểm yêu cầu ban đầu.

## Giải thích các khối mã và tham số

1. `idle_snapshot`: đầu vào là trạng thái máy; đầu ra là tệp lệnh nguyên văn và cấu hình nghỉ. Đo trước khi tạo ngữ cảnh CUDA để chương trình chẩn đoán chưa chiếm VRAM.
2. `Monitor`: đầu vào là tên lượt và tên cột driver hỗ trợ; đầu ra là CSV lấy mẫu mỗi giây. Một luồng Python đọc dữ liệu từ tiến trình nvidia-smi riêng; chỉ kết thúc tiến trình giám sát do script tạo.
3. `measure`: đầu vào là cấu hình lượt; tạo ma trận hoặc ResNet-50 có 101 đầu ra và ảnh giả 3×224×224. Đầu ra là tốc độ, bộ nhớ đỉnh và kiểm tra số hữu hạn. Không đọc ảnh hoặc CSV chia tập.
4. `timed`: làm nóng 10 bước, đo 50 lần nhân ma trận/forward hoặc 30 bước train; đầu ra là tổng thời gian đã đồng bộ và thống kê GPU đúng khoảng đo. Có thể chờ dưới 1 giây ngoài khoảng đo để phép đo ngắn trùng nhịp lấy mẫu; không kéo dài số bước đo.
5. `main`: seed=42 được đặt lại ở mỗi lượt và ghi log. Giữ 4 luồng CPU như Nhiệm vụ 06. SGD dùng lr=0.01 (độ lớn cập nhật), momentum=0.9 (ghi nhớ hướng cập nhật), weight_decay=0.0001 (phạt trọng số lớn); GradScaler bắt đầu ở 1024. Không lưu trọng số và không chọn mô hình. Seed cố định không bảo đảm thời gian đo hoặc mọi bit tính toán giống hệt khi cuDNN chọn thuật toán.
6. `write_report`: đầu vào là cấu hình, dữ liệu nghỉ và kết quả; đầu ra là báo cáo này. Cấu hình chi tiết ở [config.json](config.json), kết quả máy đọc ở [measurements.json](measurements.json), log ở [diagnosis.log](diagnosis.log), tiến độ nối dòng ở [progress.txt](progress.txt).

## Tóm tắt gửi người hướng dẫn

- Đã hoàn tất 10 phép đo, seed 42, chỉ dùng tensor ngẫu nhiên trên RTX 3070 8 GB.
- Train AMP batch 64 dùng channels_last: 54.40 / 54.53 ảnh/giây khi benchmark=False/True.
- Cùng cấu hình benchmark=True nhưng bỏ channels_last: 488.68 ảnh/giây, tăng 8.96 lần.
- Forward AMP channels_last: 1743.23 ảnh/giây; train float32 batch 32 contiguous: 258.26 ảnh/giây.
- Hai lượt chậm dùng GPU trung vị 99%, SM 1935–1950 MHz; không ghi nhận cờ hạ xung nhiệt/công suất trong mẫu đo.
- Số đo ủng hộ vấn đề ở đường huấn luyện AMP + channels_last của môi trường hiện tại; chưa định danh kernel/thư viện gây ra.
- Windows dùng Balanced; không đổi cấu hình hệ thống, không đóng chương trình khác, không dùng dữ liệu thật hay tập test.
- Bảng CPU đầu có lỗi làm tròn; đã giữ bản gốc, sửa mã và lấy bảng nghỉ sau benchmark, ghi rõ giới hạn thời điểm.
