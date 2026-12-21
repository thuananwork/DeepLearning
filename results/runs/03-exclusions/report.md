# Danh sách loại bỏ ảnh trùng Food-101

## Cách chạy

```powershell
git rev-parse --show-toplevel
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/07_exclusions.py
.venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/08_review_sheet_d6.py
```

1. Đọc danh sách SHA-256 và pHash sẵn có. Cạnh trùng là cặp trùng SHA-256 hoặc cách tối đa 4 bit. Cặp có cả hai bằng chứng được đếm một lần.
2. Đánh dấu ảnh train trùng trực tiếp với ảnh test và ảnh train trong nhóm SHA-256 có nhãn mâu thuẫn. Nếu cả hai áp dụng, ưu tiên lý do trùng với test, ghi lý do phụ trong cột `notes`.
3. Trên phần train còn lại, union-find gộp các ảnh được nối qua các cặp trùng. Cụm có nhiều nhãn bị loại cả cụm. Cụm cùng nhãn giữ đường dẫn đứng đầu theo thứ tự chữ cái.
4. `partner_path` chỉ một cạnh trùng trực tiếp để đối chiếu. Với cụm nối gián tiếp, đó có thể là ảnh trung gian. Cột `distance` ghi khoảng cách pHash, hoặc 0 khi bằng chứng là trùng SHA-256.
5. Đối chiếu số lượng với bảng đếm thực tế của Nhiệm vụ 03. Kiểm tra lại các cạnh còn lại trên danh sách loại. Giữ nguyên tập test và các ảnh bị đánh dấu sáng, tối hoặc tương phản thấp.
6. Bảng duyệt khoảng cách 6 lấy toàn bộ cặp train–test, sắp theo đường dẫn train rồi test và đánh số. Cặp khoảng cách 6 không tham gia quyết định loại. Lượt này không lấy mẫu ngẫu nhiên.

## Kết quả

Tổng train trước khi áp dụng danh sách: **75,750**. Đánh dấu loại **139** ảnh train. Còn **75,611** ảnh train.

| Lý do chính | Ảnh |
|---|---:|
| `dup_with_test` | 48 |
| `exact_label_conflict` | 4 |
| `near_label_conflict` | 2 |
| `dup_in_train_kept_other` | 85 |

Có **6** cặp trùng trong test theo cùng tiêu chí, gồm **0** cặp trùng SHA-256. Xem [danh sách cặp trong test](test_duplicate_pairs.csv).

## Kiểm tra sau khi áp dụng

- Cặp train–test trùng SHA-256 hoặc pHash ≤ 4 còn lại: **0**.
- Nhóm trùng SHA-256 còn từ hai ảnh train: **0**.
- Cụm train có nhiều nhãn còn lại: **0**.

## 10 lớp có nhiều ảnh bị loại nhất

| Lớp | Loại | Train còn lại |
|---|---:|---:|
| prime_rib | 11 | 739 |
| deviled_eggs | 4 | 746 |
| foie_gras | 4 | 746 |
| grilled_salmon | 4 | 746 |
| spaghetti_carbonara | 4 | 746 |
| baby_back_ribs | 3 | 747 |
| chicken_quesadilla | 3 | 747 |
| edamame | 3 | 747 |
| falafel | 3 | 747 |
| french_onion_soup | 3 | 747 |

Các lớp bằng số ảnh bị loại được xếp theo tên lớp.

## Train còn lại theo lớp

| Lớp | Train trước | Loại | Train còn lại | Chênh so với 750 |
|---|---:|---:|---:|---:|
| apple_pie | 750 | 1 | 749 | -1 |
| baby_back_ribs | 750 | 3 | 747 | -3 |
| baklava | 750 | 0 | 750 | 0 |
| beef_carpaccio | 750 | 1 | 749 | -1 |
| beef_tartare | 750 | 2 | 748 | -2 |
| beet_salad | 750 | 2 | 748 | -2 |
| beignets | 750 | 2 | 748 | -2 |
| bibimbap | 750 | 2 | 748 | -2 |
| bread_pudding | 750 | 0 | 750 | 0 |
| breakfast_burrito | 750 | 2 | 748 | -2 |
| bruschetta | 750 | 0 | 750 | 0 |
| caesar_salad | 750 | 1 | 749 | -1 |
| cannoli | 750 | 2 | 748 | -2 |
| caprese_salad | 750 | 2 | 748 | -2 |
| carrot_cake | 750 | 0 | 750 | 0 |
| ceviche | 750 | 2 | 748 | -2 |
| cheese_plate | 750 | 2 | 748 | -2 |
| cheesecake | 750 | 0 | 750 | 0 |
| chicken_curry | 750 | 0 | 750 | 0 |
| chicken_quesadilla | 750 | 3 | 747 | -3 |
| chicken_wings | 750 | 1 | 749 | -1 |
| chocolate_cake | 750 | 2 | 748 | -2 |
| chocolate_mousse | 750 | 1 | 749 | -1 |
| churros | 750 | 1 | 749 | -1 |
| clam_chowder | 750 | 2 | 748 | -2 |
| club_sandwich | 750 | 1 | 749 | -1 |
| crab_cakes | 750 | 1 | 749 | -1 |
| creme_brulee | 750 | 0 | 750 | 0 |
| croque_madame | 750 | 0 | 750 | 0 |
| cup_cakes | 750 | 1 | 749 | -1 |
| deviled_eggs | 750 | 4 | 746 | -4 |
| donuts | 750 | 2 | 748 | -2 |
| dumplings | 750 | 2 | 748 | -2 |
| edamame | 750 | 3 | 747 | -3 |
| eggs_benedict | 750 | 0 | 750 | 0 |
| escargots | 750 | 1 | 749 | -1 |
| falafel | 750 | 3 | 747 | -3 |
| filet_mignon | 750 | 0 | 750 | 0 |
| fish_and_chips | 750 | 0 | 750 | 0 |
| foie_gras | 750 | 4 | 746 | -4 |
| french_fries | 750 | 1 | 749 | -1 |
| french_onion_soup | 750 | 3 | 747 | -3 |
| french_toast | 750 | 1 | 749 | -1 |
| fried_calamari | 750 | 3 | 747 | -3 |
| fried_rice | 750 | 2 | 748 | -2 |
| frozen_yogurt | 750 | 0 | 750 | 0 |
| garlic_bread | 750 | 1 | 749 | -1 |
| gnocchi | 750 | 3 | 747 | -3 |
| greek_salad | 750 | 1 | 749 | -1 |
| grilled_cheese_sandwich | 750 | 1 | 749 | -1 |
| grilled_salmon | 750 | 4 | 746 | -4 |
| guacamole | 750 | 0 | 750 | 0 |
| gyoza | 750 | 0 | 750 | 0 |
| hamburger | 750 | 2 | 748 | -2 |
| hot_and_sour_soup | 750 | 0 | 750 | 0 |
| hot_dog | 750 | 3 | 747 | -3 |
| huevos_rancheros | 750 | 2 | 748 | -2 |
| hummus | 750 | 1 | 749 | -1 |
| ice_cream | 750 | 0 | 750 | 0 |
| lasagna | 750 | 3 | 747 | -3 |
| lobster_bisque | 750 | 1 | 749 | -1 |
| lobster_roll_sandwich | 750 | 3 | 747 | -3 |
| macaroni_and_cheese | 750 | 0 | 750 | 0 |
| macarons | 750 | 1 | 749 | -1 |
| miso_soup | 750 | 0 | 750 | 0 |
| mussels | 750 | 1 | 749 | -1 |
| nachos | 750 | 1 | 749 | -1 |
| omelette | 750 | 3 | 747 | -3 |
| onion_rings | 750 | 1 | 749 | -1 |
| oysters | 750 | 0 | 750 | 0 |
| pad_thai | 750 | 1 | 749 | -1 |
| paella | 750 | 3 | 747 | -3 |
| pancakes | 750 | 2 | 748 | -2 |
| panna_cotta | 750 | 2 | 748 | -2 |
| peking_duck | 750 | 1 | 749 | -1 |
| pho | 750 | 2 | 748 | -2 |
| pizza | 750 | 1 | 749 | -1 |
| pork_chop | 750 | 0 | 750 | 0 |
| poutine | 750 | 0 | 750 | 0 |
| prime_rib | 750 | 11 | 739 | -11 |
| pulled_pork_sandwich | 750 | 1 | 749 | -1 |
| ramen | 750 | 0 | 750 | 0 |
| ravioli | 750 | 2 | 748 | -2 |
| red_velvet_cake | 750 | 3 | 747 | -3 |
| risotto | 750 | 0 | 750 | 0 |
| samosa | 750 | 1 | 749 | -1 |
| sashimi | 750 | 0 | 750 | 0 |
| scallops | 750 | 0 | 750 | 0 |
| seaweed_salad | 750 | 1 | 749 | -1 |
| shrimp_and_grits | 750 | 1 | 749 | -1 |
| spaghetti_bolognese | 750 | 0 | 750 | 0 |
| spaghetti_carbonara | 750 | 4 | 746 | -4 |
| spring_rolls | 750 | 0 | 750 | 0 |
| steak | 750 | 1 | 749 | -1 |
| strawberry_shortcake | 750 | 2 | 748 | -2 |
| sushi | 750 | 0 | 750 | 0 |
| tacos | 750 | 0 | 750 | 0 |
| takoyaki | 750 | 1 | 749 | -1 |
| tiramisu | 750 | 0 | 750 | 0 |
| tuna_tartare | 750 | 0 | 750 | 0 |
| waffles | 750 | 1 | 749 | -1 |

Thời gian lập và kiểm tra danh sách: 0.011 giây.
