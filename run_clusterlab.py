"""Script khởi động dùng cho PyInstaller (và có thể chạy trực tiếp: python run_clusterlab.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from clusterlab.main import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
