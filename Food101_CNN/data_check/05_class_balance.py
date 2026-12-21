from collections import Counter
from time import perf_counter

from common import RAW, finish, parallel, read_csv, results, write_csv


def compare(job):
    # Chênh lệch được tính từ số tệp thực tế, kể cả ảnh không giải mã được.
    label, train, test = job
    return label, train, test, train - 750, test - 250


if __name__ == "__main__":
    started = perf_counter()
    counts = Counter((row["class"], row["split"]) for row in read_csv("image_stats.csv"))
    names = (RAW / "meta/classes.txt").read_text().splitlines()
    jobs = [(name, counts[name, "train"], counts[name, "test"]) for name in names]
    rows = list(results(parallel("05-balance", jobs, compare)))
    write_csv("class_balance.csv", ("class", "train", "test", "train_delta", "test_delta"), rows)
    finish(5, started, classes=len(rows), train=sum(row[1] for row in rows),
           test=sum(row[2] for row in rows), mismatched=sum(bool(r[3] or r[4]) for r in rows),
           unknown=sum(count for (_, split), count in counts.items() if split == "unknown"))

