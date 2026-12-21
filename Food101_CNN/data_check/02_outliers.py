from collections import defaultdict
from math import ceil
import random
from time import perf_counter

import numpy as np
from common import SEED, batches, finish, flatten, parallel, read_csv, results, sheet, write_csv

REASONS = ("qua-toi", "qua-sang", "tuong-phan-thap")


def flag(job):
    # Ngưỡng tính riêng trên các ảnh mở được của từng lớp.
    label, rows = job
    brightness = [float(row["mean_gray"]) for row in rows]
    contrast = [float(row["std_gray"]) for row in rows]
    low, high = np.percentile(brightness, [1, 99])
    minimum = np.percentile(contrast, 1)
    flagged = []
    for row, light, variation in zip(rows, brightness, contrast):
        candidates = ((light < low, light, low), (light > high, light, high),
                      (variation < minimum, variation, minimum))
        for reason, (selected, value, cutoff) in zip(REASONS, candidates):
            if selected:
                flagged.append((reason, row["path"], label, row["split"], value, cutoff))
    return (label, low, high, minimum, len(rows)), flagged


if __name__ == "__main__":
    started = perf_counter()
    classes = defaultdict(list)
    for row in read_csv("image_stats.csv"):
        if row["decoded"] == "1":
            classes[row["class"]].append(row)
    thresholds, flagged = [], []
    for threshold, rows in results(parallel("02-outliers", sorted(classes.items()), flag)):
        thresholds.append(threshold)
        flagged.extend(rows)
    write_csv("ngoai-lai/thresholds.csv", ("class", "brightness_p01", "brightness_p99",
              "contrast_p01", "decoded_images"), thresholds)
    write_csv("ngoai-lai/flagged.csv", ("reason", "path", "class", "split", "value", "threshold"), flagged)
    counts, samples, jobs = {}, {}, []
    for reason in REASONS:
        paths = [row[1] for row in flagged if row[0] == reason]
        n = ceil(len(paths) / 10)
        counts[reason], samples[reason] = len(paths), n
        selected = random.Random(SEED).sample(paths, n)
        for page, group in enumerate(batches(selected, 30), 1):
            jobs.append((f"ngoai-lai/{reason}_{page:02}.jpg", [(p,) for p in group], False))
    pages = list(results(parallel("02-sheets", jobs, sheet)))
    finish(2, started, counts=counts, samples=samples,
           unique_images=len({row[1] for row in flagged}), sheets=len(pages))

