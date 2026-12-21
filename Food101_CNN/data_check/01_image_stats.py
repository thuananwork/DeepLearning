from time import perf_counter

from PIL import Image, ImageStat
from common import ROOT, batches, finish, flatten, inventory, parallel, write_csv

FIELDS = ("path", "class", "split", "decoded", "format", "mode", "width",
          "height", "bytes", "mean_gray", "std_gray", "error")


def scan(batch):
    # Giải mã đầy đủ rồi lấy hai thống kê từ ảnh xám 8 bit.
    output = []
    for path, label, split, size, _ in batch:
        fmt = mode = width = height = ""
        try:
            with Image.open(ROOT / path) as image:
                fmt, mode = image.format, image.mode
                width, height = image.size
                image.load()
                stat = ImageStat.Stat(image.convert("L"))
                output.append((path, label, split, 1, fmt, mode, width, height,
                               size, stat.mean[0], stat.stddev[0], ""))
        except Exception as error:
            output.append((path, label, split, 0, fmt, mode, width, height,
                           size, "", "", f"{type(error).__name__}: {error}"))
    return output


if __name__ == "__main__":
    started = perf_counter()
    rows = list(flatten(parallel("01-stats", batches(inventory()), scan)))
    good = [r for r in rows if r[3]]
    bad = [r for r in rows if not r[3]]
    non_rgb = [r for r in good if Image.getmodebands(r[5]) != 3]
    smallest = sorted(good, key=lambda r: (r[6] * r[7], r[0]))[:20]
    write_csv("image_stats.csv", FIELDS, rows)
    write_csv("unreadable.csv", FIELDS, bad)
    write_csv("smallest_images.csv", FIELDS, smallest)
    write_csv("non_three_channel.csv", FIELDS, non_rgb)
    finish(1, started, images=len(rows), unreadable=len(bad), non_three_channel=len(non_rgb),
           smallest=[(r[0], r[6], r[7]) for r in smallest[:3]],
           average_gray=sum(r[9] for r in good) / len(good),
           average_gray_std=sum(r[10] for r in good) / len(good))

