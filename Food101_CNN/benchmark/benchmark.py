"""Đo tốc độ: chỉ mở train.csv; mô hình chỉ nhận tensor ngẫu nhiên.

Chạy từ gốc repo: .venv/Scripts/python.exe -X utf8 Food101_CNN/benchmark/benchmark.py
Không có đánh giá độ chính xác, lưu trọng số hay chọn checkpoint ở đây.
"""

import csv
import gc
import random
from time import perf_counter
import traceback

import numpy as np
from PIL import Image
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

from common import ROOT, SEED, progress, save_json, seed_all, stop


class TrainImages(Dataset):
    def __init__(self):
        # Cố định nguồn CSV; không nhận đường dẫn CSV từ tham số dòng lệnh.
        with (ROOT / "data/splits/train.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != 68033:
            raise RuntimeError("Số dòng train không phải 68033")
        # 4 batch làm nóng + 47 batch đo = 3.264 ảnh gốc, không sao chép ảnh.
        indices = random.Random(SEED).sample(range(len(rows)), 3264)
        self.rows = [rows[i] for i in indices]
        image_root = (ROOT / "data/raw/food-101/images").resolve()
        for row in self.rows:
            if not (ROOT / row["path"]).resolve().is_relative_to(image_root):
                raise ValueError("Đường dẫn train nằm ngoài images")
        # Augmentation: biến đổi ngẫu nhiên lúc đọc, giữ nguyên ảnh trên đĩa.
        self.transform = transforms.Compose([
            transforms.RandomResizedCrop(224, scale=(0.5, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.ColorJitter(0.2, 0.2),
            transforms.ToTensor(),
            transforms.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)),
        ])

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(ROOT / row["path"]) as image:
            tensor = self.transform(image.convert("RGB"))
        return tensor, int(row["label"])


def seed_worker(worker_id):
    # Mỗi tiến trình đọc ảnh có seed riêng do DataLoader sinh từ seed gốc.
    worker_seed = torch.initial_seed() % 2**32
    np.random.seed(worker_seed)
    random.seed(worker_seed)
    torch.set_num_threads(1)


def benchmark_loader(workers):
    seed_all()
    generator = torch.Generator().manual_seed(SEED)
    loader = DataLoader(TrainImages(), batch_size=64, num_workers=workers,
                        shuffle=False, pin_memory=True, prefetch_factor=2,
                        persistent_workers=True, worker_init_fn=seed_worker,
                        generator=generator)
    started = perf_counter()
    iterator = iter(loader)
    for _ in range(4):
        images, labels = next(iterator)
    startup = perf_counter() - started
    started = perf_counter()
    count = 0
    for _ in range(47):
        images, labels = next(iterator)
        count += images.shape[0]
    seconds = perf_counter() - started
    # Giải phóng các tiến trình Windows trước khi thử số worker tiếp theo.
    del iterator, loader, images, labels
    gc.collect()
    return {"workers": workers, "batch": 64, "images": count, "seconds": seconds,
            "images_per_second": count / seconds, "startup_and_warmup_seconds": startup,
            "warmup_batches": 4, "pin_memory": True, "prefetch_factor": 2}


def benchmark_model(batch, progress_base):
    seed_all()
    torch.cuda.empty_cache()
    free_before, total_memory = torch.cuda.mem_get_info()
    model = models.resnet50(weights=None, num_classes=101).cuda()
    model = model.to(memory_format=torch.channels_last).train()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9, weight_decay=1e-4)
    scaler = torch.amp.GradScaler("cuda", init_scale=1024)
    loss_fn = nn.CrossEntropyLoss()
    # Dữ liệu giả ở sẵn GPU để tách chi phí tính toán khỏi chi phí đọc/chép ảnh.
    images = torch.randn(batch, 3, 224, 224, device="cuda").to(memory_format=torch.channels_last)
    labels = torch.randint(0, 101, (batch,), device="cuda")

    def step():
        optimizer.zero_grad(set_to_none=True)
        with torch.amp.autocast("cuda", dtype=torch.float16):
            loss = loss_fn(model(images), labels)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        return loss

    # Làm nóng để thư viện CUDA chọn thuật toán trước thời gian đo chính thức.
    for _ in range(10):
        loss = step()
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    scale_before = scaler.get_scale()
    started = perf_counter()
    for index in range(50):
        loss = step()
        if (index + 1) % 10 == 0:
            print(f"model batch={batch} step={index + 1}/50", flush=True)
            progress(progress_base, f"Mo hinh batch {batch} buoc {index + 1} of 50 seed 42")
    torch.cuda.synchronize()
    seconds = perf_counter() - started
    result = {"batch": batch, "status": "ok", "steps": 50, "warmup_steps": 10,
              "seconds": seconds, "images_per_second": 50 * batch / seconds,
              "peak_allocated_gib": torch.cuda.max_memory_allocated() / 2**30,
              "peak_reserved_gib": torch.cuda.max_memory_reserved() / 2**30,
              "free_before_gib": free_before / 2**30,
              "loss_finite": bool(torch.isfinite(loss)),
              "grad_scale_before": scale_before, "grad_scale_after": scaler.get_scale()}
    if not result["loss_finite"]:
        raise RuntimeError("Loss không hữu hạn trong benchmark dữ liệu giả")
    del step, model, optimizer, scaler, images, labels, loss
    gc.collect()
    torch.cuda.empty_cache()
    return result


def main():
    seed_all()
    if not torch.cuda.is_available():
        raise RuntimeError("Benchmark này yêu cầu GPU CUDA")
    # Cho phép cuDNN tự chọn thuật toán nhanh; seed không bảo đảm từng bit giống nhau.
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.deterministic = False
    torch.set_num_threads(4)
    loader_results = []
    for index, workers in enumerate((4, 8, 10)):
        result = benchmark_loader(workers)
        loader_results.append(result)
        save_json("loader.json", {"seed": SEED, "results": loader_results})
        print(f"loader {result}", flush=True)
        progress((78, 81, 85)[index], f"Doc du lieu workers {workers} xong")

    model_results = []
    attempted = set()

    def attempt(batch, progress_base):
        attempted.add(batch)
        try:
            item = benchmark_model(batch, progress_base)
        except torch.cuda.OutOfMemoryError as exc:
            item = {"batch": batch, "status": "oom", "error": str(exc)}
        gc.collect()
        torch.cuda.empty_cache()
        model_results.append(item)
        save_json("model.json", {"seed": SEED, "results": model_results})
        print(f"model {item}", flush=True)
        # Nếu OOM, thử batch nhỏ hơn; không lặp cấu hình đã đo thành công.
        if item["status"] == "oom" and batch // 2 >= 1 and batch // 2 not in attempted:
            attempt(batch // 2, progress_base)

    for index, batch in enumerate((32, 64)):
        attempt(batch, (85, 92)[index])
        progress((92, 100)[index], f"Benchmark mo hinh batch {batch} xong")

    best_loader = max(loader_results, key=lambda item: item["images_per_second"])
    successful = [item for item in model_results if item["status"] == "ok"]
    if not successful:
        raise RuntimeError("Không có batch GPU nào chạy thành công")
    best_model = max(successful, key=lambda item: item["images_per_second"])
    speed = min(best_loader["images_per_second"], best_model["images_per_second"])
    save_json("estimate.json", {"seed": SEED, "train_images": 68033,
              "best_loader": best_loader, "best_model": best_model,
              "bottleneck": "data_loader" if best_loader["images_per_second"] <
              best_model["images_per_second"] else "gpu",
              "images_per_second": speed, "seconds_per_epoch": 68033 / speed,
              "keep_101_classes": 68033 / speed < 360,
              "note": "Ước tính lý tưởng từ hai phép đo riêng; chưa gồm validation, lưu checkpoint, I/O khi chạy đồng thời"})


if __name__ == "__main__":
    # Bắt buộc trên Windows: tiến trình worker không được tự chạy lại main().
    try:
        main()
    except BaseException:
        stop("Loi benchmark xem benchmark.log")
        traceback.print_exc()
        raise
