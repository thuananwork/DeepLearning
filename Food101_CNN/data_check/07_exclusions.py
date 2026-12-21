from collections import Counter, defaultdict, deque
import csv
from itertools import combinations
from time import perf_counter

from common import ROOT, atomic, read_csv

OUT = ROOT / "results/runs/03-exclusions"
EXCLUSIONS = ROOT / "data/splits/exclusions.csv"
REASONS = ("dup_with_test", "exact_label_conflict", "near_label_conflict", "dup_in_train_kept_other")


def save_csv(path, fields, rows):
    def write(stream):
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)
    atomic(path, write)


class UnionFind:
    # Gộp đầu mút của từng cặp trùng thành cụm liên thông.
    def __init__(self):
        self.parent = {}

    def find(self, path):
        self.parent.setdefault(path, path)
        while self.parent[path] != path:
            self.parent[path] = self.parent[self.parent[path]]
            path = self.parent[path]
        return path

    def union(self, a, b):
        left, right = self.find(a), self.find(b)
        self.parent[right] = left

    def groups(self):
        groups = defaultdict(list)
        for path in self.parent:
            groups[self.find(path)].append(path)
        return groups.values()


def load_evidence():
    # Đọc các cặp đã tính sẵn, hợp nhất bằng khóa không thứ tự.
    metadata = {}
    exact_groups = defaultdict(set)
    edges = {}

    def remember(path, label, split):
        if split not in ("train", "test") or metadata.setdefault(path, (label, split)) != (label, split):
            raise ValueError(f"Metadata không nhất quán: {path}")

    for row in read_csv("duplicates_exact.csv"):
        path = row["path"]
        remember(path, row["class"], row["split"])
        exact_groups[row["sha256"]].add(path)

    for row in read_csv("duplicates_near.csv"):
        distance = int(row["hamming"])
        if distance > 4:
            continue
        a, b = row["path_a"], row["path_b"]
        remember(a, row["class_a"], row["split_a"])
        remember(b, row["class_b"], row["split_b"])
        pair = tuple(sorted((a, b)))
        edges[pair] = (distance, False)

    for group in exact_groups.values():
        for pair in combinations(sorted(group), 2):
            edges[pair] = (0, True)
    return metadata, exact_groups, edges


def components(edges, metadata, excluded):
    groups, neighbors = UnionFind(), defaultdict(dict)
    for (a, b), (distance, _) in sorted(edges.items()):
        if a in excluded or b in excluded or any(metadata[p][1] != "train" for p in (a, b)):
            continue
        groups.union(a, b)
        neighbors[a][b] = distance
        neighbors[b][a] = distance
    return groups.groups(), neighbors


def decide(metadata, exact_groups, edges):
    reasons = defaultdict(dict)

    def add(path, reason, partner, distance):
        # Nhiều bằng chứng cho cùng lý do: chọn khoảng cách nhỏ nhất rồi theo tên tệp.
        evidence = (distance, partner)
        reasons[path][reason] = min(evidence, reasons[path].get(reason, evidence))

    for (a, b), (distance, _) in edges.items():
        sa, sb = metadata[a][1], metadata[b][1]
        if {sa, sb} == {"train", "test"}:
            train, test = (a, b) if sa == "train" else (b, a)
            add(train, "dup_with_test", test, distance)

    for group in exact_groups.values():
        if len({metadata[p][0] for p in group}) > 1:
            for path in group:
                if metadata[path][1] == "train":
                    others = [p for p in group if metadata[p][0] != metadata[path][0]]
                    add(path, "exact_label_conflict", min(others), 0)

    # Chỉ gộp các ảnh còn lại sau khi áp dụng hai luật trên.
    groups, neighbors = components(edges, metadata, reasons)
    for group in groups:
        if len({metadata[p][0] for p in group}) > 1:
            for path in sorted(group):
                partner = min(neighbors[path], key=lambda p: (
                    metadata[p][0] == metadata[path][0], neighbors[path][p], p))
                add(path, "near_label_conflict", partner, neighbors[path][partner])
            continue

        # Đi từ ảnh giữ lại theo các cạnh thật, để bằng chứng vẫn đúng cho cặp nối gián tiếp.
        keeper = min(group)
        visited, queue = {keeper}, deque([keeper])
        while queue:
            partner = queue.popleft()
            for path, distance in neighbors[partner].items():
                if path not in visited:
                    visited.add(path)
                    queue.append(path)
                    add(path, "dup_in_train_kept_other", partner, distance)

    rows = []
    for path, evidence in sorted(reasons.items()):
        ordered = [reason for reason in REASONS if reason in evidence]
        distance, partner = evidence[ordered[0]]
        rows.append((path, *metadata[path], ordered[0], partner, metadata[partner][1],
                     distance, "|".join(ordered[1:])))
    return rows


def verify(rows, metadata, exact_groups, edges):
    excluded = {row[0] for row in rows}
    assert len(excluded) == len(rows) and all(metadata[p][1] == "train" for p in excluded)
    cross = [(a, b) for a, b in edges if {metadata[a][1], metadata[b][1]} == {"train", "test"}
             and a not in excluded and b not in excluded]
    exact = [group for group in exact_groups.values()
             if sum(metadata[p][1] == "train" and p not in excluded for p in group) > 1]
    groups, _ = components(edges, metadata, excluded)
    mixed = [group for group in groups if len({metadata[p][0] for p in group}) > 1]
    counts = (len(cross), len(exact), len(mixed))
    if any(counts):
        raise ValueError(f"Kiểm tra sau loại thất bại: {counts}")
    return counts


def main():
    started = perf_counter()
    metadata, exact_groups, edges = load_evidence()
    rows = decide(metadata, exact_groups, edges)
    cross, exact, mixed = verify(rows, metadata, exact_groups, edges)
    test_pairs = [(a, metadata[a][0], b, metadata[b][0], distance, int(is_exact))
                  for (a, b), (distance, is_exact) in sorted(edges.items())
                  if metadata[a][1] == metadata[b][1] == "test"]
    balance = read_csv("class_balance.csv")
    baseline = {row["class"]: int(row["train"]) for row in balance}
    per_class = Counter(row[1] for row in rows)
    by_reason = Counter(row[3] for row in rows)
    original = sum(baseline.values())
    left = original - len(rows)
    top = sorted(baseline, key=lambda label: (-per_class[label], label))[:10]
    save_csv(EXCLUSIONS, ("path", "class", "split", "reason", "partner_path", "partner_split",
                         "distance", "notes"), rows)
    save_csv(OUT / "test_duplicate_pairs.csv",
             ("path_a", "class_a", "path_b", "class_b", "distance", "sha256_exact"), test_pairs)

    lines = [
        "# Danh sách loại bỏ ảnh trùng Food-101", "",
        "## Cách chạy", "", "```powershell",
        "git rev-parse --show-toplevel",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/07_exclusions.py",
        ".venv/Scripts/python.exe -X utf8 Food101_CNN/data_check/08_review_sheet_d6.py",
        "```", "",
        "1. Đọc danh sách SHA-256 và pHash sẵn có. Cạnh trùng là cặp trùng SHA-256 hoặc cách tối đa 4 bit. Cặp có cả hai bằng chứng được đếm một lần.",
        "2. Đánh dấu ảnh train trùng trực tiếp với ảnh test và ảnh train trong nhóm SHA-256 có nhãn mâu thuẫn. Nếu cả hai áp dụng, ưu tiên lý do trùng với test, ghi lý do phụ trong cột `notes`.",
        "3. Trên phần train còn lại, union-find gộp các ảnh được nối qua các cặp trùng. Cụm có nhiều nhãn bị loại cả cụm. Cụm cùng nhãn giữ đường dẫn đứng đầu theo thứ tự chữ cái.",
        "4. `partner_path` chỉ một cạnh trùng trực tiếp để đối chiếu. Với cụm nối gián tiếp, đó có thể là ảnh trung gian. Cột `distance` ghi khoảng cách pHash, hoặc 0 khi bằng chứng là trùng SHA-256.",
        "5. Đối chiếu số lượng với bảng đếm thực tế của Nhiệm vụ 03. Kiểm tra lại các cạnh còn lại trên danh sách loại. Giữ nguyên tập test và các ảnh bị đánh dấu sáng, tối hoặc tương phản thấp.",
        "6. Bảng duyệt khoảng cách 6 lấy toàn bộ cặp train–test, sắp theo đường dẫn train rồi test và đánh số. Cặp khoảng cách 6 không tham gia quyết định loại. Lượt này không lấy mẫu ngẫu nhiên.", "",
        "## Kết quả", "",
        f"Tổng train trước khi áp dụng danh sách: **{original:,}**. Đánh dấu loại **{len(rows):,}** ảnh train. Còn **{left:,}** ảnh train.", "",
        "| Lý do chính | Ảnh |", "|---|---:|",
        *(f"| `{r}` | {by_reason[r]} |" for r in REASONS), "",
        f"Có **{len(test_pairs)}** cặp trùng trong test theo cùng tiêu chí, gồm **{sum(row[-1] for row in test_pairs)}** cặp trùng SHA-256. Xem [danh sách cặp trong test](test_duplicate_pairs.csv).", "",
        "## Kiểm tra sau khi áp dụng", "",
        f"- Cặp train–test trùng SHA-256 hoặc pHash ≤ 4 còn lại: **{cross}**.",
        f"- Nhóm trùng SHA-256 còn từ hai ảnh train: **{exact}**.",
        f"- Cụm train có nhiều nhãn còn lại: **{mixed}**.", "",
        "## 10 lớp có nhiều ảnh bị loại nhất", "",
        "| Lớp | Loại | Train còn lại |", "|---|---:|---:|",
        *(f"| {label} | {per_class[label]} | {baseline[label] - per_class[label]} |" for label in top), "",
        "Các lớp bằng số ảnh bị loại được xếp theo tên lớp.", "",
        "## Train còn lại theo lớp", "",
        "| Lớp | Train trước | Loại | Train còn lại | Chênh so với 750 |",
        "|---|---:|---:|---:|---:|",
        *(f"| {label} | {n} | {per_class[label]} | {n - per_class[label]} | {n - per_class[label] - 750} |"
          for label, n in sorted(baseline.items())), "",
        f"Thời gian lập và kiểm tra danh sách: {perf_counter() - started:.3f} giây.",
    ]
    atomic(OUT / "report.md", lambda f: f.write("\n".join(lines) + "\n"))
    print(f"Train loại {len(rows)}, còn {left}; test có {len(test_pairs)} cặp trùng.")
    print("Lý do:", ", ".join(f"{r}={by_reason[r]}" for r in REASONS))
    print(f"Kiểm tra: train–test còn {cross}; nhóm SHA train còn {exact}; cụm train khác nhãn còn {mixed}.")


if __name__ == "__main__":
    main()

