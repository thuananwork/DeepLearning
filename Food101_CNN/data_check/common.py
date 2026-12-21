from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
import os
from pathlib import Path
import pickle
from time import perf_counter

from PIL import Image, ImageDraw, ImageFont
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/food-101"
OUT = ROOT / "results/runs/02-data-validation"
CACHE = OUT / "checkpoints"
SEED = 42
# Dùng số nhân vật lý của laptop (4), trừ 1 để chừa một nhân.
WORKERS = 3


def inventory():
    # Tra split bằng ID chính thức, duyệt tệp thực tế trên đĩa.
    splits = {}
    for split in ("train", "test"):
        for key in (RAW / "meta" / f"{split}.txt").read_text().splitlines():
            if key in splits:
                raise ValueError(f"ID lặp trong metadata: {key}")
            splits[key] = split
    rows = []
    for path in sorted((RAW / "images").rglob("*")):
        if path.is_file():
            key = path.relative_to(RAW / "images").with_suffix("").as_posix()
            rows.append((path.relative_to(ROOT).as_posix(), path.parent.name,
                         splits.get(key, "unknown"), path.stat().st_size,
                         path.stat().st_mtime_ns))
    return rows


def batches(rows, size=256):
    return [rows[i:i + size] for i in range(0, len(rows), size)]


def atomic(path, write, mode="w"):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    kwargs = {} if "b" in mode else {"encoding": "utf-8", "newline": ""}
    with tmp.open(mode, **kwargs) as f:
        write(f)
    tmp.replace(path)


def parallel(stage, jobs, worker, initializer=None, initargs=(), key=None):
    # Mỗi lô được ghi nguyên tử. Lần chạy lại chỉ gửi những lô chưa hoàn tất.
    fingerprint = hashlib.sha256(pickle.dumps(key if key is not None else jobs)).hexdigest()[:20]
    folder = CACHE / stage / fingerprint
    paths = [folder / f"{i:05}.pkl" for i in range(len(jobs))]
    pending = [(i, job) for i, job in enumerate(jobs) if not paths[i].exists()]
    with tqdm(total=len(jobs), initial=len(jobs) - len(pending), desc=stage) as bar:
        if pending:
            with ProcessPoolExecutor(WORKERS, initializer=initializer, initargs=initargs) as pool:
                from concurrent.futures import as_completed
                futures = {pool.submit(worker, job): i for i, job in pending}
                for future in as_completed(futures):
                    result = future.result()
                    atomic(paths[futures[future]], lambda f: pickle.dump(result, f), "wb")
                    bar.update()
    return paths


def results(paths):
    for path in paths:
        with path.open("rb") as f:
            yield pickle.load(f)


def flatten(paths):
    for chunk in results(paths):
        yield from chunk


def write_csv(name, fields, rows):
    def write(f):
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)
    atomic(OUT / name, write)


def read_csv(name):
    with (OUT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def finish(step, started, **info):
    path = OUT / f"step_{step:02}.json"
    active_seconds = round(perf_counter() - started, 3)
    info = {"seconds": active_seconds, "workers": WORKERS, "seed": SEED, **info}
    atomic(path, lambda f: json.dump(info, f, ensure_ascii=False, indent=2))
    print(json.dumps(info, ensure_ascii=False))


def sheet(job):
    # Mỗi ô chứa một ảnh hoặc hai ảnh để đối chiếu, nhãn gồm lớp và tên tệp.
    filename, entries, paired = job
    columns, rows = (4, 5) if paired else (5, 6)
    tile_width, tile_height = (352, 172) if paired else (176, 172)
    canvas = Image.new("RGB", (columns * tile_width, rows * tile_height), "white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=12)
    for index, paths in enumerate(entries):
        x = (index % columns) * tile_width
        y = (index // columns) * tile_height
        for offset, relative in enumerate(paths):
            path = ROOT / relative
            left = x + 176 * offset
            try:
                with Image.open(path) as original:
                    image = original.convert("RGB")
                    image.thumbnail((166, 131))
                    canvas.paste(image, (left + (176 - image.width) // 2, y + 4))
            except OSError:
                draw.text((left + 5, y + 55), "Read error", fill="red", font=font)
            draw.text((left + 5, y + 136), path.parent.name, fill="black", font=font)
            draw.text((left + 5, y + 151), path.name, fill="black", font=font)
    atomic(OUT / filename, lambda f: canvas.save(f, format="JPEG", quality=88), "wb")
    return filename

