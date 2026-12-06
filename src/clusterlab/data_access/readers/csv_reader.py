"""Đọc file CSV có dòng tiêu đề (BR01).

BẢN DEMO: phân hệ đọc dữ liệu thuộc phần của Duy (gồm cả JSON và Factory
Method). File này chỉ đủ để GUI demo chạy được luồng CSV.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from clusterlab.shared.exceptions import InvalidDataError


class CSVReader:
    def read(self, path) -> pd.DataFrame:
        path = Path(path)
        if not path.is_file():
            raise InvalidDataError(f"Không tìm thấy file: {path}")
        try:
            df = pd.read_csv(path)
        except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as exc:
            raise InvalidDataError(f"File CSV không hợp lệ: {exc}") from exc
        if df.empty or df.shape[1] == 0:
            raise InvalidDataError("File CSV không có dữ liệu")
        return df
