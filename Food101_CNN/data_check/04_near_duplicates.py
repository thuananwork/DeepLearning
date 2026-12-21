from collections import Counter, defaultdict
from itertools import combinations
import random
from time import perf_counter

import imagehash
from PIL import Image
from common import ROOT, SEED, batches, finish, flatten, inventory, parallel, results, sheet, write_csv

CATEGORIES = ("train_train", "test_test", "train_test", "unknown")
SHEET_DISTANCES = (0, 2, 4, 6, 8)


def perceptual_hash(batch):
    # pHash mặc định 8x8 cho 64 bit. Giữ riêng lỗi giải mã.
    output = []
    for path, label, split, *_ in batch:
        try:
            with Image.open(ROOT / path) as image:
                hashed = int(str(imagehash.phash(image, hash_size=8)), 16)
            output.append((path, label, split, hashed, ""))
        except Exception as error:
            output.append((path, label, split, None, f"{type(error).__name__}: {error}"))
    return output


def init_search(hashes, split_names):
    # Bốn chỉ mục 16 bit. Cặp cách <=10 phải có một đoạn cách <=2, <=2, <=2
    # hoặc <=1 tương ứng. Nếu đều vượt, tổng sẽ ít nhất là 3+3+3+2=11.
    global HASHES, SPLITS, INDEXES, MASKS
    HASHES, SPLITS = hashes, split_names
    INDEXES = []
    for shift in (0, 16, 32, 48):
        buckets = defaultdict(list)
        for index, value in enumerate(hashes):
            buckets[(value >> shift) & 65535].append(index)
        INDEXES.append(buckets)
    one_bit = [1 << bit for bit in range(16)]
    radius_one = [0, *one_bit]
    radius_two = [*radius_one, *(a | b for a, b in combinations(one_bit, 2))]
    MASKS = (radius_two, radius_two, radius_two, radius_one)


def find_pairs(indices):
    counts = Counter()
    pairs = []
    for i in indices:
        value = HASHES[i]
        candidates = set()
        for shift, buckets, masks in zip((0, 16, 32, 48), INDEXES, MASKS):
            block = (value >> shift) & 65535
            for mask in masks:
                candidates.update(buckets.get(block ^ mask, ()))
        for j in sorted(candidates):
            if j <= i:
                continue
            distance = (value ^ HASHES[j]).bit_count()
            if distance > 10:
                continue
            a, b = SPLITS[i], SPLITS[j]
            if "unknown" in (a, b):
                category = "unknown"
            else:
                category = f"{a}_{b}" if a == b else "train_test"
            counts[distance, category] += 1
            if distance <= 8:
                pairs.append((i, j, distance, category))
    return counts, pairs


if __name__ == "__main__":
    started = perf_counter()
    all_rows = list(flatten(parallel("04-phash", batches(inventory()), perceptual_hash)))
    rows = [row for row in all_rows if row[3] is not None]
    write_csv("phash_errors.csv", ("path", "error"), ((r[0], r[4]) for r in all_rows if r[4]))
    hash_values = [row[3] for row in rows]
    split_names = [row[2] for row in rows]
    jobs = batches(list(range(len(rows))), 128)
    checkpoints = parallel("04-pairs", jobs, find_pairs, init_search,
                           (hash_values, split_names), key=rows)
    counts, selected = Counter(), []
    for batch_counts, batch_pairs in results(checkpoints):
        counts.update(batch_counts)
        selected.extend(batch_pairs)

    write_csv("near_counts.csv", ("hamming", *CATEGORIES),
              ((d, *(counts[d, c] for c in CATEGORIES)) for d in range(11)))
    write_csv("duplicates_near.csv",
              ("path_a", "class_a", "split_a", "path_b", "class_b", "split_b", "hamming", "category"),
              ((*rows[i][:3], *rows[j][:3], d, c) for i, j, d, c in selected))
    jobs, sample_rows = [], []
    for distance in SHEET_DISTANCES:
        pairs = [(rows[i][0], rows[j][0]) for i, j, d, _ in selected if d == distance]
        sample = random.Random(SEED).sample(pairs, min(20, len(pairs)))
        if sample:
            jobs.append((f"gan-trung/hamming_{distance:02}.jpg", sample, True))
        sample_rows.extend((distance, *p) for p in sample)
    list(results(parallel("04-sheets", jobs, sheet)))
    write_csv("gan-trung/samples.csv", ("hamming", "path_a", "path_b"), sample_rows)
    finish(4, started, hashed=len(rows), errors=len(all_rows) - len(rows),
           pairs_le8=len(selected), counts={d: {c: counts[d, c] for c in CATEGORIES} for d in range(11)},
           samples={d: sum(r[0] == d for r in sample_rows) for d in SHEET_DISTANCES})

