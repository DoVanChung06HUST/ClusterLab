"""ExportRequest: yêu cầu lưu/xuất một kết quả phân cụm (UC06)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class ExportFormat(str, Enum):
    CSV = "csv"
    JSON = "json"


@dataclass(frozen=True)
class ExportRequest:
    run_id: str
    path: Path
    export_format: ExportFormat = ExportFormat.CSV

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", Path(self.path))
        object.__setattr__(self, "export_format", ExportFormat(self.export_format))
        if not self.run_id:
            raise ValueError("Thiếu mã lần chạy cần xuất")
