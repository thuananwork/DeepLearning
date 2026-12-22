"""Tải bằng torchvision; không mở ảnh, không ghi đè dữ liệu đã có."""

from datetime import datetime
import shutil
import traceback

from common import ROOT, SEED, progress, save_json, seed_all, stop


def main():
    from torchvision.datasets import Food101
    from torchvision.datasets.utils import check_integrity

    seed_all()
    free = shutil.disk_usage(ROOT).free / 2**30
    if free < 20:
        raise RuntimeError(f"Chỉ còn {free:.2f} GiB, cần ít nhất 20 GiB")
    raw = ROOT / "data/raw"
    destination = raw / "food-101"
    # Một thư mục dở dang cần được xử lý riêng để tránh ghi đè ảnh gốc.
    if destination.exists():
        raise RuntimeError("food-101 đã tồn tại; dừng để bảo vệ dữ liệu gốc")
    progress(15, "Bat dau tai va giai nen Food101 bang torchvision")
    started = datetime.now().astimezone().isoformat()
    dataset = Food101(root=str(raw), download=True)
    archive = raw / "food-101.tar.gz"
    # torchvision kiểm MD5 trước giải nén; xác nhận lại tệp nén, không giải mã ảnh.
    md5_ok = check_integrity(str(archive), Food101._MD5)
    if not md5_ok:
        raise RuntimeError("MD5 của tệp nén không khớp")
    result = {"seed": SEED, "started": started,
              "finished": datetime.now().astimezone().isoformat(), "free_before_gib": free,
              "archive": str(archive.relative_to(ROOT)), "md5": Food101._MD5,
              "md5_ok": md5_ok, "metadata_train_count": len(dataset),
              "classes": len(dataset.classes), "decoded_images": 0}
    save_json("download.json", result)
    print(result, flush=True)
    progress(55, "Tai giai nen va MD5 Food101 xong")


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        stop("Loi tai du lieu xem download.log")
        traceback.print_exc()
        raise
