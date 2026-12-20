# Cấu trúc dự án và quy ước file

> Cập nhật 17/12/2026. Mọi tên thư mục và tên file dùng **tiếng Anh**. Nội dung file có thể bằng tiếng Việt.
> **Nguyên tắc: chỉ tạo thư mục hoặc file khi thật sự có thứ để bỏ vào.** Không tạo sẵn thư mục rỗng.
> Mẫu tham khảo: `D:\ThacSi\CoSoToanHocTrongTriTueNhanTao\DoAnMonHoc\CCA_ECG_PTBXL` (một thư mục chứa code, các thứ còn lại nằm ngoài).
> Hiện chỉ làm trên máy của An. Bạn Thanh tham gia sau.

## 1. Cây thư mục

Đang có:
```
D:\ThacSi\MangNoronVaHocSau\DoAnMonHoc\
├─ BaoCao\                      báo cáo Word (An tự viết), slide, kịch bản thuyết trình
└─ DeepLearning\
   ├─ docs\                     tài liệu CHO AN ĐỌC (tiếng Anh tên, Word/PDF)
   │  ├─ assignment\            đề bài của cô (PDF) và bản dịch tiếng Việt
   │  └─ lessons\               các bài học khái niệm (.docx)
   ├─ ai-guide\                 file .md cho Claude / Codex đọc và làm theo
   └─ results\
      └─ runs\00-environment\   báo cáo kiểm tra môi trường
```

Sẽ tạo **khi cần** (chưa tạo):
```
   ├─ Food101_CNN\              thư mục CODE chính (tạo khi có file code đầu tiên)
   │  └─ common, data_check, baseline, cnn, demo, configs  (từng thư mục con tạo khi có code)
   ├─ tools\                    script chạy lại (.ps1), requirements.txt
   ├─ data\raw, data\splits     dữ liệu gốc (không sửa) và danh sách tách train/validation/test
   ├─ results\figures, results\tables
   └─ .venv\                    môi trường Python
```

## 1b. Hai máy và GitHub
Laptop của An không có GPU, nên huấn luyện chạy trên máy bàn của em trai An. Code đi qua GitHub (repo private), dữ liệu Food-101 **không** đưa lên GitHub, kết quả nhỏ đi về qua GitHub hoặc Drive. Xem `mentor-rules.md` mục G và `detailed-plan.md` mục "Quy trình hai máy". Laptop là máy mang đi trình bày cuối cùng, chỉ chạy demo bằng CPU.

## 2. Ai đọc file nào

| Loại | Định dạng | Người đọc | Nơi lưu |
|---|---|---|---|
| Bài học, khái niệm | .docx | An | `docs\lessons\` |
| Đề bài của cô, bản dịch | .pdf, .docx | An | `docs\assignment\` |
| Quy tắc, kế hoạch, yêu cầu, nhật ký | .md | Claude, Codex | `ai-guide\` |
| Code | .py, .ps1 | Codex, An | `Food101_CNN\`, `tools\` |
| Kết quả chạy | .md, .csv, .png | An, Claude | `results\` |
| Báo cáo, slide, kịch bản | .docx, .pptx | Cô, Viện | `BaoCao\` |

## 3. Việc chia giữa Claude, Codex và An
- **An:** học, quyết định, tự viết báo cáo, chạy và hiểu từng bước.
- **Claude (người hướng dẫn):** dạy, giải thích, lập dàn ý, rà soát lập luận, soạn prompt, nhận xét bản nháp. Claude chạy trong môi trường Linux, **không dùng được GPU và máy Windows của An**.
- **Codex (trên Windows của An):** cài môi trường, tải dữ liệu, viết và chạy code, ghi kết quả.
- **Mọi công cụ AI (Claude, Codex) phải được khai báo ở trang bìa báo cáo.**

## 4. Quy trình giao việc cho Codex
1. Claude soạn prompt **ngay trong chat**, kèm luật chung trong `codex-conventions.md`.
2. An gửi cho Codex, chạy xong gửi kết quả lại cho Claude.
3. Claude đọc kết quả, giải thích, hướng dẫn bước tiếp.
4. An phải **đọc hiểu** code Codex viết trước khi chạy huấn luyện chính thức.

## 5. Danh sách bài học (Word, trong `docs\lessons\`)

| Bài | Nội dung |
|---|---|
| 01 | Mô hình, deep learning, baseline (đã xong) |
| 02 | Chia train / validation / test, rò rỉ dữ liệu, seed |
| 03 | Kiểm chứng dữ liệu ảnh: trùng lặp, mã băm, độ sáng, nhãn sai |
| 04 | Tiền xử lý và tăng cường dữ liệu |
| 05 | HOG + SVM (baseline không deep learning) |
| 06 | Mạng nơ-ron cơ bản |
| 07 | CNN: tích chập, pooling |
| 08 | Quy trình huấn luyện, overfitting, checkpoint |
| 09 | BatchNorm, dropout, ablation, chọn kiến trúc trên validation |
| 10 | Transfer learning |
| 11 | Độ đo: top-1, top-5, F1, confusion matrix, ngưỡng (threshold) |
| 12 | Phân tích lỗi, Grad-CAM, ViT |
| 13 | Viết báo cáo và luyện vấn đáp |
