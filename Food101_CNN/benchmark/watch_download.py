"""Đọc tiến độ tqdm trong log tải hiện tại, không can thiệp vào dữ liệu gốc.

Chỉ dùng khi chạy download_data.py với đầu ra chuyển vào download.log.
Thoát khi có download.json hoặc khi bước tải ghi STOP.
"""

import re
import time

from common import OUT, progress


def main():
    log = OUT / "download.log"
    last_time = 0
    last_percent = -1
    while not (OUT / "download.json").exists():
        progress_text = (OUT / "progress.txt").read_text(encoding="ascii")
        if progress_text.splitlines()[-1].startswith("STOP|"):
            return
        if log.exists():
            # Chỉ đọc cuối log, hỗ trợ cả chuyển hướng UTF-16 và UTF-8 trên Windows.
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 16384))
                text = stream.read().decode("utf-8", errors="ignore").replace("\x00", "")
            matches = re.findall(r"(\d{1,3})%", text)
            if matches:
                percent = min(100, int(matches[-1]))
                if percent != last_percent and time.monotonic() - last_time >= 120:
                    # 35 đơn vị cho truyền tệp; 5 đơn vị còn lại cho MD5/giải nén.
                    progress(15 + int(35 * percent / 100), f"Tai Food101 {percent} percent seed 42")
                    last_time = time.monotonic()
                    last_percent = percent
        time.sleep(20)


if __name__ == "__main__":
    main()
