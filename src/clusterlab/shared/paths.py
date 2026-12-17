"""Tìm đường dẫn tài nguyên tương đối, chạy được cả khi đóng gói PyInstaller."""

from __future__ import annotations

import sys
from pathlib import Path


def app_root() -> Path:
    """Thư mục gốc chứa configs/ và datasets/.

    Khi chạy từ mã nguồn: thư mục gốc project. Khi đóng gói PyInstaller:
    thư mục giải nén tạm (sys._MEIPASS).
    """
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        return Path(bundle)
    return Path(__file__).resolve().parents[3]


def resource_path(*parts: str) -> Path:
    return app_root().joinpath(*parts)
