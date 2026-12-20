# Nhiệm vụ 01 — Kiểm tra môi trường

Ngày kiểm tra: 17/12/2026. Máy Dell Inspiron 3580.

**Kết quả: dừng ở bước 2.** Windows nhận hai bộ điều hợp đồ họa Intel và AMD, và danh sách thiết bị đang hiện diện không có thiết bị PCI của NVIDIA. PowerShell không tìm thấy `nvidia-smi` trong PATH hay tại hai vị trí cài đặt tiêu chuẩn đã kiểm tra. Tên GPU NVIDIA, VRAM và phiên bản driver NVIDIA vì vậy không có số liệu để ghi.

| Hạng mục | Kết quả |
|---|---|
| Hệ điều hành | Microsoft Windows 11 Pro 64-bit, phiên bản hệ thống `10.0.26300`, build `26300` |
| Python mặc định | `3.14.8` |
| Python khác do `py` liệt kê | CPython `3.11.18` (Astral/uv) |
| RAM vật lý Windows báo cáo | 12.754.665.472 byte (~11,88 GiB) |
| Ổ D: chứa dự án | Trống 41.420.529.664 byte (~38,58 GiB) |
| Ổ C: | Trống 69.947.822.080 byte (~65,14 GiB) |
| Bộ điều hợp đồ họa | Intel(R) UHD Graphics 620, driver `27.20.100.9664` |
| Bộ điều hợp đồ họa | Radeon (TM) 520, driver `26.20.15026.1` |

## Lệnh đã chạy trong PowerShell

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture
Get-CimInstance Win32_ComputerSystem | Format-List Manufacturer,Model,TotalPhysicalMemory
python --version
py -0p
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
nvidia-smi
Get-CimInstance Win32_VideoController | Format-List Name,DriverVersion,PNPDeviceID,AdapterRAM
Get-PnpDevice -PresentOnly | Where-Object { $_.Class -eq 'Display' -or $_.InstanceId -like 'PCI\VEN_10DE*' } | Format-List Status,Class,FriendlyName,InstanceId
Get-Item 'C:\Windows\System32\nvidia-smi.exe','C:\Program Files\NVIDIA Corporation\NVSMI\nvidia-smi.exe' -ErrorAction SilentlyContinue | Select-Object FullName
Get-PSDrive -Name D,C | Format-List Name,Free,Used
Get-ChildItem -Force data/raw
Test-Path .venv
```

1. Hai lệnh `Get-CimInstance` đầu đọc phiên bản Windows, tên máy và dung lượng RAM. `python --version` cho biết Python mà lệnh `python` gọi, còn `py -0p` liệt kê các bản Python cùng đường dẫn.
2. `nvidia-smi` truy vấn GPU, bộ nhớ GPU và driver NVIDIA. Vì lệnh không có sẵn, `Get-CimInstance Win32_VideoController` và `Get-PnpDevice -PresentOnly` kiểm tra trực tiếp thiết bị Windows nhận, gồm các thiết bị có mã hãng PCI `VEN_10DE` của NVIDIA. `Get-Item` kiểm tra hai đường dẫn thường gặp của chương trình.
3. `Get-PSDrive` đọc chỗ trống trên ổ đĩa theo byte. `Get-ChildItem` kiểm tra thư mục dữ liệu gốc (trống) và `Test-Path` kiểm tra `.venv` (chưa tồn tại).

## Trạng thái các bước còn lại

Các bước 3–7 chưa chạy theo điều kiện dừng của nhiệm vụ. Chưa tạo `.venv` và `tools/requirements.txt`, chưa kiểm tra PyTorch CUDA, chưa tải hay đếm Food-101, và chưa đo tốc độ đọc 200 ảnh. Không có phép lấy mẫu nên lần kiểm tra phần cứng này không sử dụng seed. Không có lần huấn luyện, chia tập hoặc thí nghiệm nào.
