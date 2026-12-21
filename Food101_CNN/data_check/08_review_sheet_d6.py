import csv
from time import perf_counter

from PIL import Image, ImageDraw, ImageFont

from common import ROOT, atomic, read_csv

OUT = ROOT / "results/runs/03-exclusions"
FIELDS = ("number", "path_a", "path_b", "split_a", "split_b", "class_a", "class_b")
PAGE_SIZE = 16


def review_pairs():
    # Chuẩn hóa hướng để train luôn nằm bên trái. Lấy tất cả cặp, không lấy mẫu.
    pairs = set()
    for row in read_csv("duplicates_near.csv"):
        if int(row["hamming"]) != 6 or {row["split_a"], row["split_b"]} != {"train", "test"}:
            continue
        train, test = ("a", "b") if row["split_a"] == "train" else ("b", "a")
        pairs.add((row[f"path_{train}"], row[f"path_{test}"],
                   "train", "test", row[f"class_{train}"], row[f"class_{test}"]))
    return [(number, *pair) for number, pair in enumerate(sorted(pairs), 1)]


def draw_page(rows, path):
    # Mỗi hàng là một cặp, có số lớn và nhãn tập ngay trên khung ảnh.
    width, height = 774, 148
    canvas = Image.new("RGB", (width, height * len(rows)), "#ffffff")
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.load_default(size=16)
    number_font = ImageFont.load_default(size=20)
    body = ImageFont.load_default(size=14)

    for index, (number, train, test, train_split, test_split, train_class, test_class) in enumerate(rows):
        y = height * index
        draw.rectangle((0, y, width - 1, y + height - 2), fill="#eef2f5")
        draw.text((14, y + 12), str(number), font=number_font, fill="#112536")
        for x, relative, split, label in ((54, train, train_split, train_class),
                                          (414, test, test_split, test_class)):
            image_path = ROOT / relative
            with Image.open(image_path) as original:
                thumb = original.convert("RGB")
                thumb.thumbnail((158, 132))
            canvas.paste(thumb, (x, y + 7))
            draw.text((x + 169, y + 12), split.upper(), font=heading, fill="#163f70")
            draw.text((x + 169, y + 39), label, font=body, fill="#112536")
            draw.text((x + 169, y + 59), image_path.name, font=body, fill="#112536")
    atomic(path, lambda f: canvas.save(f, format="JPEG", quality=92), "wb")


if __name__ == "__main__":
    started = perf_counter()
    rows = review_pairs()
    paths = []
    for offset in range(0, len(rows), PAGE_SIZE):
        suffix = "" if offset == 0 else f"-{offset // PAGE_SIZE + 1:02}"
        path = OUT / f"cap-khoang-cach-6{suffix}.jpg"
        draw_page(rows[offset:offset + PAGE_SIZE], path)
        paths.append(path.name)

    def write(stream):
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        writer.writerows(rows)

    atomic(OUT / "cap-khoang-cach-6.csv", write)
    print(f"Khoảng cách 6: {len(rows)} cặp train–test, {len(paths)} bảng ảnh, {perf_counter() - started:.3f} giây.")

