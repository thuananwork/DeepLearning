"""Ghi phiên bản, cấu hình và kiểm tra phép tính thực trên GPU."""

import importlib.metadata as metadata
import platform
import shutil
import subprocess
import sys
import traceback

from common import OUT, ROOT, SEED, progress, save_json, seed_all, stop


def main():
    import torch
    import torchvision
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name

    seed_all()
    roots = ["torch", "torchvision", "numpy", "pandas", "scikit-learn",
             "scikit-image", "pillow", "imagehash", "matplotlib", "tqdm"]
    # Lấy đúng dòng pip freeze cho các gói yêu cầu và phụ thuộc trực tiếp của chúng.
    selected = {canonicalize_name(name) for name in roots}
    for name in roots:
        for text in metadata.requires(name) or []:
            req = Requirement(text)
            if req.marker is None or req.marker.evaluate({"extra": ""}):
                selected.add(canonicalize_name(req.name))
    frozen = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    (OUT / "pip-freeze.txt").write_text(frozen, encoding="utf-8")
    lines = [line for line in frozen.splitlines()
             if canonicalize_name(line.split("==")[0]) in selected]
    (ROOT / "tools/requirements-gpu.txt").write_text(
        "--extra-index-url https://download.pytorch.org/whl/cu128\n" + "\n".join(lines) + "\n",
        encoding="utf-8")

    result = {"seed": SEED, "python": platform.python_version(), "platform": platform.platform(),
              "torch": torch.__version__, "torchvision": torchvision.__version__,
              "cuda_runtime": torch.version.cuda, "cuda_available": torch.cuda.is_available(),
              "cuda_index": "cu128", "free_disk_gib": shutil.disk_usage(ROOT).free / 2**30}
    assert result["python"].startswith("3.12.")
    assert torch.__version__.split("+")[0] == "2.10.0"
    assert torchvision.__version__.split("+")[0] == "0.25.0"
    assert result["cuda_available"], "CUDA không sẵn sàng"
    props = torch.cuda.get_device_properties(0)
    result.update(gpu=props.name, vram_gib=props.total_memory / 2**30,
                  compute_capability=list(torch.cuda.get_device_capability()),
                  bfloat16_native=torch.cuda.is_bf16_supported(including_emulation=False))
    # Dùng cùng đầu vào nhỏ để so với float32, kiểm tra hữu hạn và thực sự ở CUDA.
    a = torch.randn(256, 256, device="cuda")
    b = torch.randn(256, 256, device="cuda")
    reference = a @ b
    checks = {}
    for name, dtype in [("float32", torch.float32), ("float16", torch.float16),
                        ("bfloat16", torch.bfloat16)]:
        try:
            c = a.to(dtype) @ b.to(dtype)
            torch.cuda.synchronize()
            error = (c.float() - reference).norm() / reference.norm()
            checks[name] = {"ok": c.is_cuda and bool(torch.isfinite(c).all()),
                            "relative_l2_error": error.item(), "device": str(c.device)}
        except RuntimeError as exc:
            checks[name] = {"ok": False, "error": str(exc)}
    result["matmul"] = checks
    assert all(item["ok"] for item in checks.values()), checks
    save_json("environment.json", result)
    save_json("config.json", {"seed": SEED, "root": str(ROOT), "run": str(OUT),
              "train_images": 68033, "classes": 101, "input_size": 224,
              "loader_batch": 64, "loader_workers": [4, 8, 10], "loader_images": 3008,
              "model": "resnet50", "weights": None, "model_batches": [32, 64],
              "warmup_steps": 10, "timed_steps": 50, "amp": "float16",
              "memory_format": "channels_last", "cudnn_benchmark": True,
              "optimizer": {"name": "SGD", "lr": 0.01, "momentum": 0.9, "weight_decay": 1e-4},
              "loss": "CrossEntropyLoss", "grad_scaler_init_scale": 1024,
              "loader_warmup_batches": 4, "prefetch_factor": 2,
              "pin_memory": True, "persistent_workers": True,
              "main_torch_threads": 4, "worker_torch_threads": 1,
              "transforms": {"RandomResizedCrop": {"size": 224, "scale": [0.5, 1.0]},
                  "RandomHorizontalFlip": {"p": 0.5}, "ColorJitter": [0.2, 0.2],
                  "ToTensor": True, "Normalize": {"mean": [0.485, 0.456, 0.406],
                                                       "std": [0.229, 0.224, 0.225]}},
              "note": "Benchmark tốc độ; không đảm bảo bitwise deterministic; không chọn checkpoint"})
    print(result, flush=True)
    progress(15, "Moi truong GPU san sang seed 42")


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        stop("Loi kiem tra moi truong xem environment.log")
        traceback.print_exc()
        raise
