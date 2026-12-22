"""Tiện ích riêng cho lần đo GPU; không gọi lại mã kiểm tra ảnh cũ."""

from datetime import datetime
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/runs/05-gpu-benchmark"
SEED = 42


def progress(done, message):
    # Chỉ ghi nối thêm, ASCII; phần trăm nguyên có thể lặp khi kiểm tra 2.000 tệp.
    message.encode("ascii")
    if "|" in message:
        raise ValueError("Nội dung tiến độ không được chứa dấu phân cách")
    with (OUT / "progress.txt").open("a", encoding="ascii") as stream:
        stream.write(f"{done}|100|{datetime.now():%H:%M:%S}|{message}\n")


def save_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def seed_all():
    # Seed là số khởi tạo bộ sinh ngẫu nhiên, giúp lặp lại cách lấy mẫu.
    import numpy as np
    import torch
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(SEED)
    print(f"seed={SEED}; local_time={datetime.now().astimezone().isoformat()}", flush=True)


def stop(message):
    # Giữ nguyên thông tin lỗi đầy đủ ở log; tiến độ chỉ chứa ASCII.
    with (OUT / "progress.txt").open("a", encoding="ascii") as stream:
        stream.write(f"STOP|{datetime.now():%H:%M:%S}|{message}\n")
