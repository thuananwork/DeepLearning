# Chia Food-101 thành train, validation và test

## Cách làm

1. Đọc danh sách từ `meta/train.txt` và `meta/test.txt`, tạo đường dẫn tương đối từ gốc repo. Bỏ 143 đường dẫn trong `exclusions.csv` khỏi train gốc.
2. Chia phân tầng nghĩa là chia riêng từng lớp để mỗi món đều có ảnh ở cả train và validation. Lấy `round(số ảnh × 0.10)` từ mỗi lớp làm validation.
3. Duyệt tên lớp theo thứ tự chữ cái. Trong mỗi lớp, sắp xếp đường dẫn trước khi xáo trộn bằng một bộ sinh `random.Random(42)` dùng xuyên suốt. Danh sách có cùng thứ tự đầu vào sẽ cho cùng kết quả khi chạy lại với cùng seed.
4. Giữ toàn bộ test theo thứ tự trong `meta/test.txt`. Gán chỉ số lớp 0–100 theo tên lớp đã sắp xếp và ghi các tệp với kết thúc dòng LF.

## Lệnh chạy từ gốc repo

```powershell
git rev-parse --show-toplevel
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/09_make_split.py
```

Tổng số ảnh: **68,033 train**, **7,574 validation**, **25,250 test**.

## Số ảnh mỗi lớp

| Chỉ số | Lớp | Train | Validation | Test |
|---:|---|---:|---:|---:|
| 0 | apple_pie | 674 | 75 | 250 |
| 1 | baby_back_ribs | 672 | 75 | 250 |
| 2 | baklava | 675 | 75 | 250 |
| 3 | beef_carpaccio | 673 | 75 | 250 |
| 4 | beef_tartare | 673 | 75 | 250 |
| 5 | beet_salad | 672 | 75 | 250 |
| 6 | beignets | 673 | 75 | 250 |
| 7 | bibimbap | 673 | 75 | 250 |
| 8 | bread_pudding | 675 | 75 | 250 |
| 9 | breakfast_burrito | 673 | 75 | 250 |
| 10 | bruschetta | 675 | 75 | 250 |
| 11 | caesar_salad | 674 | 75 | 250 |
| 12 | cannoli | 673 | 75 | 250 |
| 13 | caprese_salad | 673 | 75 | 250 |
| 14 | carrot_cake | 675 | 75 | 250 |
| 15 | ceviche | 673 | 75 | 250 |
| 16 | cheese_plate | 673 | 75 | 250 |
| 17 | cheesecake | 675 | 75 | 250 |
| 18 | chicken_curry | 675 | 75 | 250 |
| 19 | chicken_quesadilla | 672 | 75 | 250 |
| 20 | chicken_wings | 674 | 75 | 250 |
| 21 | chocolate_cake | 673 | 75 | 250 |
| 22 | chocolate_mousse | 674 | 75 | 250 |
| 23 | churros | 674 | 75 | 250 |
| 24 | clam_chowder | 673 | 75 | 250 |
| 25 | club_sandwich | 674 | 75 | 250 |
| 26 | crab_cakes | 674 | 75 | 250 |
| 27 | creme_brulee | 675 | 75 | 250 |
| 28 | croque_madame | 674 | 75 | 250 |
| 29 | cup_cakes | 674 | 75 | 250 |
| 30 | deviled_eggs | 671 | 75 | 250 |
| 31 | donuts | 673 | 75 | 250 |
| 32 | dumplings | 673 | 75 | 250 |
| 33 | edamame | 672 | 75 | 250 |
| 34 | eggs_benedict | 675 | 75 | 250 |
| 35 | escargots | 674 | 75 | 250 |
| 36 | falafel | 672 | 75 | 250 |
| 37 | filet_mignon | 675 | 75 | 250 |
| 38 | fish_and_chips | 675 | 75 | 250 |
| 39 | foie_gras | 671 | 75 | 250 |
| 40 | french_fries | 674 | 75 | 250 |
| 41 | french_onion_soup | 672 | 75 | 250 |
| 42 | french_toast | 674 | 75 | 250 |
| 43 | fried_calamari | 672 | 75 | 250 |
| 44 | fried_rice | 673 | 75 | 250 |
| 45 | frozen_yogurt | 675 | 75 | 250 |
| 46 | garlic_bread | 674 | 75 | 250 |
| 47 | gnocchi | 672 | 75 | 250 |
| 48 | greek_salad | 674 | 75 | 250 |
| 49 | grilled_cheese_sandwich | 674 | 75 | 250 |
| 50 | grilled_salmon | 671 | 75 | 250 |
| 51 | guacamole | 675 | 75 | 250 |
| 52 | gyoza | 675 | 75 | 250 |
| 53 | hamburger | 673 | 75 | 250 |
| 54 | hot_and_sour_soup | 675 | 75 | 250 |
| 55 | hot_dog | 672 | 75 | 250 |
| 56 | huevos_rancheros | 673 | 75 | 250 |
| 57 | hummus | 674 | 75 | 250 |
| 58 | ice_cream | 675 | 75 | 250 |
| 59 | lasagna | 672 | 75 | 250 |
| 60 | lobster_bisque | 674 | 75 | 250 |
| 61 | lobster_roll_sandwich | 672 | 75 | 250 |
| 62 | macaroni_and_cheese | 674 | 75 | 250 |
| 63 | macarons | 674 | 75 | 250 |
| 64 | miso_soup | 675 | 75 | 250 |
| 65 | mussels | 674 | 75 | 250 |
| 66 | nachos | 674 | 75 | 250 |
| 67 | omelette | 672 | 75 | 250 |
| 68 | onion_rings | 674 | 75 | 250 |
| 69 | oysters | 675 | 75 | 250 |
| 70 | pad_thai | 674 | 75 | 250 |
| 71 | paella | 672 | 75 | 250 |
| 72 | pancakes | 673 | 75 | 250 |
| 73 | panna_cotta | 673 | 75 | 250 |
| 74 | peking_duck | 674 | 75 | 250 |
| 75 | pho | 673 | 75 | 250 |
| 76 | pizza | 674 | 75 | 250 |
| 77 | pork_chop | 675 | 75 | 250 |
| 78 | poutine | 675 | 75 | 250 |
| 79 | prime_rib | 665 | 74 | 250 |
| 80 | pulled_pork_sandwich | 674 | 75 | 250 |
| 81 | ramen | 675 | 75 | 250 |
| 82 | ravioli | 673 | 75 | 250 |
| 83 | red_velvet_cake | 672 | 75 | 250 |
| 84 | risotto | 675 | 75 | 250 |
| 85 | samosa | 674 | 75 | 250 |
| 86 | sashimi | 675 | 75 | 250 |
| 87 | scallops | 675 | 75 | 250 |
| 88 | seaweed_salad | 674 | 75 | 250 |
| 89 | shrimp_and_grits | 674 | 75 | 250 |
| 90 | spaghetti_bolognese | 675 | 75 | 250 |
| 91 | spaghetti_carbonara | 671 | 75 | 250 |
| 92 | spring_rolls | 675 | 75 | 250 |
| 93 | steak | 674 | 75 | 250 |
| 94 | strawberry_shortcake | 673 | 75 | 250 |
| 95 | sushi | 675 | 75 | 250 |
| 96 | tacos | 675 | 75 | 250 |
| 97 | takoyaki | 674 | 75 | 250 |
| 98 | tiramisu | 675 | 75 | 250 |
| 99 | tuna_tartare | 675 | 75 | 250 |
| 100 | waffles | 674 | 75 | 250 |

## Kiểm tra

- a. ĐẠT — train + val = 75,607, test = 25,250
- b. ĐẠT — giao train–val, train–test, val–test = [0, 0, 0] và mỗi tập có đường dẫn duy nhất
- c. ĐẠT — 0 ảnh loại xuất hiện lại
- d. ĐẠT — lớp lấy từ thư mục chứa ảnh, đủ 101 lớp ở mỗi tập
- e. ĐẠT — 0 đường dẫn thiếu
- f. ĐẠT — 0 nhóm trùng SHA-256 và 0 cặp pHash ≤ 4 bắc qua hai tập

Kiểm tra g đối chiếu SHA-256 của CSV sau hai lần chạy độc lập.

- g. ĐẠT — SHA-256 của train.csv và val.csv giống nhau qua hai lần chạy độc lập.

Đã chạy script hai lần. Sau mỗi lần dùng `Get-FileHash -Algorithm SHA256 -LiteralPath @("data/splits/train.csv","data/splits/val.csv")` để lấy mã kiểm tra của hai CSV.

| CSV | SHA-256 lần 1 | SHA-256 lần 2 |
|---|---|---|
| train.csv | BE1B68A4AAE14EBCDBC992EF44B6CC75B8942E4F60BF656DAA5AFDAAB6B738DB | BE1B68A4AAE14EBCDBC992EF44B6CC75B8942E4F60BF656DAA5AFDAAB6B738DB |
| val.csv | 3AE4CE0A848CAF98201C6E0BE503ABC6FBD30976EFFC4C320C97245DE44A3631 | 3AE4CE0A848CAF98201C6E0BE503ABC6FBD30976EFFC4C320C97245DE44A3631 |
