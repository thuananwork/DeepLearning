"""Chỉ kiểm tra đường dẫn/kích thước; không import PIL và không giải mã ảnh.

Đây là ngoại lệ kiểm kê siêu dữ liệu được Nhiệm vụ 06 cho phép đọc test.csv.
Không được dùng script này để chọn mô hình hoặc đo tốc độ.
"""

from collections import Counter
import csv
import hashlib
import traceback

from common import ROOT, SEED, progress, save_json, stop


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    print(f"seed={SEED}; metadata only, decoded_images=0", flush=True)
    raw = ROOT / "data/raw/food-101/images"
    split_names = ("train", "val", "test")
    expected = {"train": 68033, "val": 7574, "test": 25250}
    stats_path = ROOT / "results/runs/02-data-validation/image_stats.csv"
    stats = read_rows(stats_path)
    if not stats or not {"path", "class", "bytes"} <= stats[0].keys():
        raise RuntimeError("Thiếu cột path/class/bytes trong image_stats.csv")
    print(f"image_stats columns={list(stats[0])}", flush=True)
    splits = {name: read_rows(ROOT / f"data/splits/{name}.csv") for name in split_names}
    errors = []
    all_files = []
    class_dirs = sorted(p for p in raw.iterdir() if p.is_dir())
    for directory in class_dirs:
        all_files.extend(p for p in directory.iterdir() if p.is_file())
    disk_counts = Counter(p.parent.name for p in all_files)
    expected_stats = Counter(row["class"] for row in stats)
    total = sum(map(len, splits.values())) + len(stats) + len(all_files)
    done = 0
    last_record = 0

    def tick():
        nonlocal done, last_record
        done += 1
        if done - last_record >= 2000 or done == total:
            progress(55 + min(19, int(20 * done / total)),
                     f"Kiem tra file {done} of {total} seed 42")
            last_record = done

    def error(kind, path, expected_value, actual):
        errors.append({"kind": kind, "path": path,
                       "expected": str(expected_value), "actual": str(actual)})

    # Kiểm kê ảnh trên đĩa chỉ bằng tên và stat; không đọc nội dung ảnh.
    actual_sizes = {}
    for path in all_files:
        relative = path.relative_to(ROOT).as_posix()
        actual_sizes[relative] = path.stat().st_size
        tick()
    if len(all_files) != 101000:
        error("raw_count", "images", 101000, len(all_files))
    if len(class_dirs) != 101:
        error("class_count", "images", 101, len(class_dirs))
    for name in sorted(set(disk_counts) | set(expected_stats)):
        if disk_counts[name] != 1000 or disk_counts[name] != expected_stats[name]:
            error("raw_class_count", name, f"1000; CSV={expected_stats[name]}", disk_counts[name])
    if len(stats) != 101000 or len({r["path"] for r in stats}) != 101000:
        error("stats_count_unique", str(stats_path), 101000, len(stats))
    for row in stats:
        relative = row["path"].replace("\\", "/")
        actual = actual_sizes.get(relative)
        if actual != int(row["bytes"]):
            error("file_bytes", relative, row["bytes"], actual)
        if relative.split("/")[-2] != row["class"]:
            error("stats_class", relative, row["class"], relative.split("/")[-2])
        tick()

    # Duyệt test.csv đúng một mục đích: kiểm kê tồn tại, nhãn và số lượng.
    split_info = {}
    label_map = {p.name: index for index, p in enumerate(class_dirs)}
    for name, rows in splits.items():
        counts = Counter(row["class"] for row in rows)
        existing = Counter()
        seen = set()
        for row in rows:
            relative = row["path"].replace("\\", "/")
            path = ROOT / relative
            if not path.resolve().is_relative_to(raw.resolve()):
                error("outside_raw", relative, str(raw), str(path))
            if path.is_file():
                existing[path.parent.name] += 1
            else:
                error("missing_path", relative, "file exists", "missing")
            if relative in seen:
                error("duplicate_path", relative, "unique", name)
            seen.add(relative)
            if row["class"] != path.parent.name or label_map.get(row["class"]) != int(row["label"]):
                error("split_label", relative, label_map.get(path.parent.name), row["label"])
            tick()
        if len(rows) != expected[name]:
            error("split_count", name, expected[name], len(rows))
        if len(counts) != 101:
            error("split_classes", name, 101, len(counts))
        for cls in sorted(set(counts) | set(existing)):
            if counts[cls] != existing[cls]:
                error("split_class_count", f"{name}/{cls}", counts[cls], existing[cls])
        split_info[name] = {"rows": len(rows), "classes": len(counts),
                            "existing": sum(existing.values()), "counts": dict(counts)}

    # Ghi mọi sai lệch, kể cả khi nhiều; không chỉ lấy vài ví dụ.
    with (ROOT / "results/runs/05-gpu-benchmark/validation_errors.csv").open(
            "w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["kind", "path", "expected", "actual"])
        writer.writeheader()
        writer.writerows(errors)
    hashes = {name: hashlib.sha256((ROOT / f"data/splits/{name}.csv").read_bytes()).hexdigest()
              for name in split_names}
    result = {"seed": SEED, "decoded_images": 0, "raw_images": len(all_files),
              "raw_classes": len(class_dirs), "stats_rows": len(stats),
              "byte_mismatches": sum(e["kind"] == "file_bytes" for e in errors),
              "errors": len(errors), "splits": split_info, "split_sha256": hashes,
              "raw_class_counts": dict(disk_counts), "stats_columns": list(stats[0])}
    save_json("validation.json", result)
    if errors:
        raise RuntimeError(f"Có {len(errors)} sai lệch; xem validation_errors.csv")
    progress(75, "Kiem tra du lieu xong khong sai lech")
    print("PASS: 101000 images; 101 classes; all bytes and split paths match", flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        stop("Loi kiem tra du lieu xem validation.log va validation_errors.csv")
        traceback.print_exc()
        raise
