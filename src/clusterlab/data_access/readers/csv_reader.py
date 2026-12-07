"""Đọc file CSV có dòng tiêu đề (BR01)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from clusterlab.data_access.readers._conversion import build_dataset
from clusterlab.shared.exceptions import DataFormatError, EmptyDatasetError
from clusterlab.shared.interfaces import DatasetReader
from clusterlab.shared.models import Dataset


class CSVReader(DatasetReader):
    def __init__(self, delimiter: str = ",") -> None:
        self._delimiter = delimiter

    def read(self, path: Path) -> Dataset:
        path = Path(path)
        try:
            df = pd.read_csv(path, sep=self._delimiter, dtype=str, encoding="utf-8-sig")
        except pd.errors.EmptyDataError as exc:
            raise EmptyDatasetError(f"{path.name}: file rỗng") from exc
        except (pd.errors.ParserError, UnicodeDecodeError) as exc:
            raise DataFormatError(f"{path.name}: không đọc được CSV ({exc})") from exc
        self._check_header(path, [str(c) for c in df.columns])
        records = [tuple(None if pd.isna(v) else v for v in row) for row in df.itertuples(index=False)]
        return build_dataset(path.name, [str(c).strip() for c in df.columns], records)

    @staticmethod
    def _check_header(path: Path, columns: list[str]) -> None:
        if any(c.startswith("Unnamed:") or not c.strip() for c in columns):
            raise DataFormatError(f"{path.name}: dòng tiêu đề có cột không tên")
        if all(_looks_numeric(c) for c in columns):
            raise DataFormatError(f"{path.name}: thiếu dòng tiêu đề (dòng đầu toàn số)")
        stripped = [c.strip() for c in columns]
        if len(set(stripped)) != len(stripped) or any(_is_mangled(c, stripped) for c in stripped):
            raise DataFormatError(f"{path.name}: tên cột bị trùng")


def _looks_numeric(text: str) -> bool:
    try:
        float(text)
    except ValueError:
        return False
    return True


def _is_mangled(col: str, columns: list[str]) -> bool:
    # pandas đổi cột trùng "a" thành "a.1"; phát hiện lại để báo lỗi rõ ràng
    base, dot, suffix = col.rpartition(".")
    return bool(dot) and suffix.isdigit() and base in columns
