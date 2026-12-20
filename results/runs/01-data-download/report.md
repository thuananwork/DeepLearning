# Nhiệm vụ 02 — Môi trường CPU và tải Food-101

## Môi trường

- Python 3.11.18 trong `.venv`.
- Đã import 10 thư viện: torch 2.10.0+cpu, torchvision 0.25.0+cpu, numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, scikit-image 0.26.0, pillow 13.0.0, imagehash 5.0.3, matplotlib 3.11.2, tqdm 4.70.2.
- `torch.cuda.is_available() == False`, `torch.version.cuda == None`.
- Ổ D trước khi tải còn 34,966,568,960 byte (32.57 GiB), đạt ngưỡng kiểm tra 15 GiB.

## Kiểm kê

- Tệp ảnh trong `data/raw`: 101,000. Số lớp trong `meta/classes.txt`: 101.
- Train: 75,750 mục metadata, 75,750 mục có tệp.
- Test: 25,250 mục metadata, 25,250 mục có tệp.
- Tệp thiếu: 0. Tệp ảnh thừa trong `images`: 0.
- Ảnh bên ngoài `images`: 0. Lần kiểm kê đầu đánh dấu `license_agreement.txt` vì tên khác quy ước dự kiến. Đã kiểm tra đầu tệp bằng `Get-Content -TotalCount 4 data/raw/food-101/license_agreement.txt` và xác nhận đây là tài liệu giấy phép đi kèm bộ dữ liệu. Không phát hiện tệp bất thường khác.
- Thư mục ngoài cấu trúc dự kiến: 0. Nhãn chưa khai báo: 0.
- ID lặp trong metadata: train 0, test 0. ID chung hai tập: 0.
- Tệp trên đĩa được gán vào train hoặc test theo đúng đường dẫn trong metadata. Kiểm kê này chỉ đối chiếu đường dẫn, chưa kiểm tra nội dung ảnh hoặc ảnh gần trùng.

| Lớp | Train theo meta | Train có tệp | Test theo meta | Test có tệp |
|---|---:|---:|---:|---:|
| apple_pie | 750 | 750 | 250 | 250 |
| baby_back_ribs | 750 | 750 | 250 | 250 |
| baklava | 750 | 750 | 250 | 250 |
| beef_carpaccio | 750 | 750 | 250 | 250 |
| beef_tartare | 750 | 750 | 250 | 250 |
| beet_salad | 750 | 750 | 250 | 250 |
| beignets | 750 | 750 | 250 | 250 |
| bibimbap | 750 | 750 | 250 | 250 |
| bread_pudding | 750 | 750 | 250 | 250 |
| breakfast_burrito | 750 | 750 | 250 | 250 |
| bruschetta | 750 | 750 | 250 | 250 |
| caesar_salad | 750 | 750 | 250 | 250 |
| cannoli | 750 | 750 | 250 | 250 |
| caprese_salad | 750 | 750 | 250 | 250 |
| carrot_cake | 750 | 750 | 250 | 250 |
| ceviche | 750 | 750 | 250 | 250 |
| cheesecake | 750 | 750 | 250 | 250 |
| cheese_plate | 750 | 750 | 250 | 250 |
| chicken_curry | 750 | 750 | 250 | 250 |
| chicken_quesadilla | 750 | 750 | 250 | 250 |
| chicken_wings | 750 | 750 | 250 | 250 |
| chocolate_cake | 750 | 750 | 250 | 250 |
| chocolate_mousse | 750 | 750 | 250 | 250 |
| churros | 750 | 750 | 250 | 250 |
| clam_chowder | 750 | 750 | 250 | 250 |
| club_sandwich | 750 | 750 | 250 | 250 |
| crab_cakes | 750 | 750 | 250 | 250 |
| creme_brulee | 750 | 750 | 250 | 250 |
| croque_madame | 750 | 750 | 250 | 250 |
| cup_cakes | 750 | 750 | 250 | 250 |
| deviled_eggs | 750 | 750 | 250 | 250 |
| donuts | 750 | 750 | 250 | 250 |
| dumplings | 750 | 750 | 250 | 250 |
| edamame | 750 | 750 | 250 | 250 |
| eggs_benedict | 750 | 750 | 250 | 250 |
| escargots | 750 | 750 | 250 | 250 |
| falafel | 750 | 750 | 250 | 250 |
| filet_mignon | 750 | 750 | 250 | 250 |
| fish_and_chips | 750 | 750 | 250 | 250 |
| foie_gras | 750 | 750 | 250 | 250 |
| french_fries | 750 | 750 | 250 | 250 |
| french_onion_soup | 750 | 750 | 250 | 250 |
| french_toast | 750 | 750 | 250 | 250 |
| fried_calamari | 750 | 750 | 250 | 250 |
| fried_rice | 750 | 750 | 250 | 250 |
| frozen_yogurt | 750 | 750 | 250 | 250 |
| garlic_bread | 750 | 750 | 250 | 250 |
| gnocchi | 750 | 750 | 250 | 250 |
| greek_salad | 750 | 750 | 250 | 250 |
| grilled_cheese_sandwich | 750 | 750 | 250 | 250 |
| grilled_salmon | 750 | 750 | 250 | 250 |
| guacamole | 750 | 750 | 250 | 250 |
| gyoza | 750 | 750 | 250 | 250 |
| hamburger | 750 | 750 | 250 | 250 |
| hot_and_sour_soup | 750 | 750 | 250 | 250 |
| hot_dog | 750 | 750 | 250 | 250 |
| huevos_rancheros | 750 | 750 | 250 | 250 |
| hummus | 750 | 750 | 250 | 250 |
| ice_cream | 750 | 750 | 250 | 250 |
| lasagna | 750 | 750 | 250 | 250 |
| lobster_bisque | 750 | 750 | 250 | 250 |
| lobster_roll_sandwich | 750 | 750 | 250 | 250 |
| macaroni_and_cheese | 750 | 750 | 250 | 250 |
| macarons | 750 | 750 | 250 | 250 |
| miso_soup | 750 | 750 | 250 | 250 |
| mussels | 750 | 750 | 250 | 250 |
| nachos | 750 | 750 | 250 | 250 |
| omelette | 750 | 750 | 250 | 250 |
| onion_rings | 750 | 750 | 250 | 250 |
| oysters | 750 | 750 | 250 | 250 |
| pad_thai | 750 | 750 | 250 | 250 |
| paella | 750 | 750 | 250 | 250 |
| pancakes | 750 | 750 | 250 | 250 |
| panna_cotta | 750 | 750 | 250 | 250 |
| peking_duck | 750 | 750 | 250 | 250 |
| pho | 750 | 750 | 250 | 250 |
| pizza | 750 | 750 | 250 | 250 |
| pork_chop | 750 | 750 | 250 | 250 |
| poutine | 750 | 750 | 250 | 250 |
| prime_rib | 750 | 750 | 250 | 250 |
| pulled_pork_sandwich | 750 | 750 | 250 | 250 |
| ramen | 750 | 750 | 250 | 250 |
| ravioli | 750 | 750 | 250 | 250 |
| red_velvet_cake | 750 | 750 | 250 | 250 |
| risotto | 750 | 750 | 250 | 250 |
| samosa | 750 | 750 | 250 | 250 |
| sashimi | 750 | 750 | 250 | 250 |
| scallops | 750 | 750 | 250 | 250 |
| seaweed_salad | 750 | 750 | 250 | 250 |
| shrimp_and_grits | 750 | 750 | 250 | 250 |
| spaghetti_bolognese | 750 | 750 | 250 | 250 |
| spaghetti_carbonara | 750 | 750 | 250 | 250 |
| spring_rolls | 750 | 750 | 250 | 250 |
| steak | 750 | 750 | 250 | 250 |
| strawberry_shortcake | 750 | 750 | 250 | 250 |
| sushi | 750 | 750 | 250 | 250 |
| tacos | 750 | 750 | 250 | 250 |
| takoyaki | 750 | 750 | 250 | 250 |
| tiramisu | 750 | 750 | 250 | 250 |
| tuna_tartare | 750 | 750 | 250 | 250 |
| waffles | 750 | 750 | 250 | 250 |

## Đo tốc độ đọc

- Seed 42, lấy 200 mục train không lặp bằng `random.Random(42).sample(..., 200)`.
- Pillow mở và giải mã toàn bộ ảnh với `Image.open()` và `image.load()`. Tổng 2.3292 giây, trung bình 11.646 ms/ảnh.
- Đo một lượt ngay sau tải và kiểm kê. Bộ đệm của hệ điều hành có thể ảnh hưởng kết quả.


## Lệnh và cách thực hiện

1. `git rev-parse --show-toplevel` xác nhận gốc kho Git đúng là `D:/ThacSi/MangNoronVaHocSau/DoAnMonHoc/DeepLearning`.
2. `py -3.11 --version` không tìm được bản do uv cài. `py -0p` liệt kê tên đầy đủ và `py -V:Astral/CPython3.11.18 -m venv .venv` tạo môi trường bằng Python 3.11.18.
3. `.venv/Scripts/python.exe -m pip install -r tools/requirements-cpu.txt` cài thư viện. Hai gói `+cpu` lấy từ kho wheel CPU của PyTorch. `.venv/Scripts/python.exe -m pip check` kiểm tra phụ thuộc và báo không có lỗi.
4. `Get-PSDrive D` kiểm tra dung lượng. `curl.exe -IL --max-time 20 https://data.vision.ee.ethz.ch/cvl/food-101.tar.gz` chỉ đọc header HTTP, báo tệp nén 4.996.278.331 byte. Đoạn Python kiểm tra lại ngưỡng 15 GiB trước khi tải.
5. `.venv/Scripts/python.exe -X utf8 -u (Join-Path $env:TEMP 'food101-nhiem-vu-02.py')` chạy đoạn kiểm tra tạm. Đoạn này import thư viện và kiểm tra CUDA, sau đó gọi `Food101(root=Path("data/raw"), split=split, download=True)` lần lượt với `train` và `test`. Hai split dùng chung kho ảnh. Sau khi tải và giải nén, đoạn kiểm tra đối chiếu tên ảnh với `classes.txt`, `train.txt` và `test.txt`, rồi mở 200 ảnh train đã lấy mẫu với seed 42 để đo tốc độ.
6. `git check-ignore -v -- .venv/Scripts/python.exe data/raw/food-101/images/example.jpg` xác nhận quy tắc `.venv/` và `data/raw/` trong `.gitignore`. `git ls-files -- .venv data/raw` không liệt kê tệp nào. `git status --short --branch --untracked-files=all` kiểm tra thay đổi. Không có lệnh add, commit hay push.


## Trạng thái Git cuối

```text
## main...origin/main
 M ai-guide/detailed-plan.md
 M ai-guide/topic-food101.md
?? results/runs/01-data-download/report.md
?? tools/requirements-cpu.txt
```

Hai thay đổi trong ai-guide đã có từ đầu. Tác vụ không chạy huấn luyện hay chia validation.
