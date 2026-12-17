"""Đọc file TSV: mở rộng CSVReader chỉ bằng cách đổi ký tự phân tách."""

from __future__ import annotations

from clusterlab.data_access.readers.csv_reader import CSVReader


class TSVReader(CSVReader):
    def __init__(self) -> None:
        super().__init__(delimiter="\t")
