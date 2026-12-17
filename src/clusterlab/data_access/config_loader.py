"""Đọc file cấu hình JSON của ứng dụng."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from clusterlab.shared.exceptions import ConfigFileError
from clusterlab.shared.models import AppConfig
from clusterlab.shared.paths import resource_path

DEFAULT_CONFIG_PATH = ("configs", "app_config.json")


def load_app_config(path: Optional[Path] = None) -> AppConfig:
    """Không có file thì dùng giá trị mặc định; file sai định dạng thì báo lỗi."""
    path = Path(path) if path is not None else resource_path(*DEFAULT_CONFIG_PATH)
    if not path.is_file():
        return AppConfig()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ConfigFileError(f"{path.name}: không đọc được cấu hình ({exc})") from exc
    if not isinstance(data, dict):
        raise ConfigFileError(f"{path.name}: cấu hình phải là một đối tượng JSON")
    return AppConfig.from_dict(data)
