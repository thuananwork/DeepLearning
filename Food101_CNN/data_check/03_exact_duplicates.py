from collections import defaultdict
from hashlib import file_digest
from time import perf_counter

from common import ROOT, batches, finish, flatten, inventory, parallel, write_csv


def digest(batch):
    # Đọc byte của tệp, không cần giải mã ảnh.
    output = []
    for path, label, split, *_ in batch:
        try:
            with (ROOT / path).open("rb") as image:
                output.append((file_digest(image, "sha256").hexdigest(), path, label, split, ""))
        except OSError as error:
            output.append(("", path, label, split, str(error)))
    return output


if __name__ == "__main__":
    started = perf_counter()
    groups = defaultdict(list)
    errors = []
    for hashed, path, label, split, error in flatten(
        parallel("03-sha256", batches(inventory()), digest)
    ):
        if error:
            errors.append((path, error))
        else:
            groups[hashed].append((path, label, split))

    entries = []
    conflicts = []
    counts = dict(train_train=0, test_test=0, train_test=0)
    group_count = 0
    for hashed, group in sorted(groups.items()):
        if len(group) < 2:
            continue
        group_count += 1
        splits = [row[2] for row in group]
        categories = []
        for category, present in (("train_train", splits.count("train") > 1),
                                  ("test_test", splits.count("test") > 1),
                                  ("train_test", "train" in splits and "test" in splits)):
            if present:
                counts[category] += 1
                categories.append(category)
        conflict = len({row[1] for row in group}) > 1
        for path, label, split in group:
            entry = (hashed, path, label, split, len(group), "|".join(categories), int(conflict))
            entries.append(entry)
            if conflict:
                conflicts.append(entry)
    fields = ("sha256", "path", "class", "split", "group_size", "categories", "label_conflict")
    write_csv("duplicates_exact.csv", fields, entries)
    write_csv("duplicates_exact_label_conflicts.csv", fields, conflicts)
    write_csv("sha256_errors.csv", ("path", "error"), errors)
    finish(3, started, groups=group_count, images=len(entries), categories=counts,
           conflict_groups=len({row[0] for row in conflicts}), errors=len(errors))

