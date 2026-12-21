from collections import Counter, defaultdict
import csv
from itertools import combinations
from pathlib import PurePosixPath
import random

from common import RAW, ROOT, SEED, atomic, read_csv

SPLITS = ROOT / "data/splits"
REPORT = ROOT / "results/runs/04-split/report.md"
PREFIX = (RAW / "images").relative_to(ROOT).as_posix()


def check(letter, ok, detail):
    message = f"{letter}. {'ĐẠT' if ok else 'LỖI'} — {detail}"
    print(message, flush=True)
    if not ok:
        raise SystemExit(1)
    return message


def original_paths(split):
    ids = (RAW / "meta" / f"{split}.txt").read_text(encoding="utf-8").splitlines()
    return [f"{PREFIX}/{item}.jpg" for item in ids]


def label_of(path):
    return PurePosixPath(path).parent.name


def make_split(train, excluded):
    # Sắp xếp cả tên lớp và đường dẫn để thứ tự đầu vào luôn cố định.
    by_class = defaultdict(list)
    for path in sorted(set(train) - excluded):
        by_class[label_of(path)].append(path)

    rng = random.Random(SEED)
    fit, validation = [], []
    for name, paths in sorted(by_class.items()):
        size = round(len(paths) * 0.10)
        if not 0 < size < len(paths):
            raise ValueError(f"Lớp {name} không đủ ảnh ở hai tập, validation dự kiến {size}")
        rng.shuffle(paths)
        validation.extend(paths[:size])
        fit.extend(paths[size:])
    return fit, validation


def duplicate_crossings(locations):
    # Kiểm tra lại bằng kết quả Nhiệm vụ 03, không tính lại băm của ảnh.
    exact = defaultdict(set)
    for row in read_csv("duplicates_exact.csv"):
        if row["path"] in locations:
            exact[row["sha256"]].add(locations[row["path"]])
    exact_cross = sum(len(splits) > 1 for splits in exact.values())

    near_cross = 0
    for row in read_csv("duplicates_near.csv"):
        a, b = locations.get(row["path_a"]), locations.get(row["path_b"])
        if a and b and a != b and int(row["hamming"]) <= 4:
            near_cross += 1
    return exact_cross, near_cross


def write_split(name, paths, labels):
    def write(stream):
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("path", "class", "label"))
        for path in paths:
            label = label_of(path)
            writer.writerow((path, label, labels[label]))
    atomic(SPLITS / f"{name}.csv", write)


def main():
    source_train, test = original_paths("train"), original_paths("test")
    with (SPLITS / "exclusions.csv").open(encoding="utf-8-sig", newline="") as stream:
        exclusions = list(csv.DictReader(stream))
    excluded = {row["path"] for row in exclusions}

    if (len(source_train) != 75750 or len(set(source_train)) != 75750
            or len(exclusions) != 143 or len(excluded) != 143
            or not excluded <= set(source_train)
            or any(row["split"] != "train" or row["class"] != label_of(row["path"])
                   for row in exclusions)):
        raise SystemExit("LỖI đầu vào: cần 75.750 ảnh train và đúng 143 đường dẫn loại hợp lệ.")

    train, val = make_split(source_train, excluded)
    splits = {"train": train, "val": val, "test": test}
    sets = {name: set(paths) for name, paths in splits.items()}
    names = sorted((RAW / "meta/classes.txt").read_text(encoding="utf-8").splitlines())
    labels = {name: index for index, name in enumerate(names)}
    counts = {name: Counter(map(label_of, paths)) for name, paths in splits.items()}

    # Chỉ xuất tệp sau khi mọi kiểm tra cấu trúc và rò rỉ đã đạt.
    log = [check("a", len(train) + len(val) == 75607 and len(test) == 25250,
                 f"train + val = {len(train) + len(val):,}, test = {len(test):,}")]
    overlaps = [len(a & b) for a, b in combinations(sets.values(), 2)]
    log.append(check("b", not any(overlaps) and all(len(sets[n]) == len(splits[n]) for n in splits),
                     f"giao train–val, train–test, val–test = {overlaps} và mỗi tập có đường dẫn duy nhất"))
    present = set().union(*sets.values())
    unexpected = excluded & present
    log.append(check("c", not unexpected, f"{len(unexpected)} ảnh loại xuất hiện lại"))
    log.append(check("d", len(names) == len(labels) == 101
                     and all(set(counter) == set(labels) for counter in counts.values()),
                     "lớp lấy từ thư mục chứa ảnh, đủ 101 lớp ở mỗi tập"))
    missing = [path for path in sorted(present) if not (ROOT / path).is_file()]
    log.append(check("e", not missing, f"{len(missing)} đường dẫn thiếu"
                     + (f", ví dụ {missing[0]}" if missing else "")))
    locations = {path: name for name, paths in sets.items() for path in paths}
    exact, near = duplicate_crossings(locations)
    log.append(check("f", exact == near == 0,
                     f"{exact} nhóm trùng SHA-256 và {near} cặp pHash ≤ 4 bắc qua hai tập"))

    atomic(SPLITS / "classes.txt",
           lambda f: f.writelines(f"{index} {name}\n" for name, index in labels.items()))
    for name, paths in splits.items():
        write_split(name, paths, labels)

    report = [
        "# Chia Food-101 thành train, validation và test", "",
        "## Cách làm", "",
        "1. Đọc danh sách từ `meta/train.txt` và `meta/test.txt`, tạo đường dẫn tương đối từ gốc repo. Bỏ 143 đường dẫn trong `exclusions.csv` khỏi train gốc.",
        "2. Chia phân tầng nghĩa là chia riêng từng lớp để mỗi món đều có ảnh ở cả train và validation. Lấy `round(số ảnh × 0.10)` từ mỗi lớp làm validation.",
        f"3. Duyệt tên lớp theo thứ tự chữ cái. Trong mỗi lớp, sắp xếp đường dẫn trước khi xáo trộn bằng một bộ sinh `random.Random({SEED})` dùng xuyên suốt. Danh sách có cùng thứ tự đầu vào sẽ cho cùng kết quả khi chạy lại với cùng seed.",
        "4. Giữ toàn bộ test theo thứ tự trong `meta/test.txt`. Gán chỉ số lớp 0–100 theo tên lớp đã sắp xếp và ghi các tệp với kết thúc dòng LF.", "",
        "## Lệnh chạy từ gốc repo", "", "```powershell",
        "git rev-parse --show-toplevel",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/09_make_split.py",
        "```", "",
        f"Tổng số ảnh: **{len(train):,} train**, **{len(val):,} validation**, **{len(test):,} test**.", "",
        "## Số ảnh mỗi lớp", "", "| Chỉ số | Lớp | Train | Validation | Test |",
        "|---:|---|---:|---:|---:|",
        *(f"| {index} | {name} | {counts['train'][name]} | {counts['val'][name]} | {counts['test'][name]} |"
          for name, index in labels.items()),
        "", "## Kiểm tra", "", *(f"- {line}" for line in log), "",
        "Kiểm tra g đối chiếu SHA-256 của CSV sau hai lần chạy độc lập.",
    ]
    atomic(REPORT, lambda f: f.write("\n".join(report) + "\n"))
    print(f"Train {len(train):,}; validation {len(val):,}; test {len(test):,}; seed {SEED}.")


if __name__ == "__main__":
    main()

