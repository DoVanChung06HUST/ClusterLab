"""Đọc file JSON dạng mảng bản ghi: [{"a": 1, "b": 2}, ...] (BR01)."""

from __future__ import annotations

import json
from pathlib import Path

from clusterlab.data_access.readers._conversion import build_dataset
from clusterlab.shared.exceptions import DataFormatError, EmptyDatasetError
from clusterlab.shared.interfaces import DatasetReader
from clusterlab.shared.models import Dataset


class JSONReader(DatasetReader):
    def read(self, path: Path) -> Dataset:
        path = Path(path)
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise DataFormatError(f"{path.name}: JSON không hợp lệ ({exc.msg}, dòng {exc.lineno})") from exc
        except UnicodeDecodeError as exc:
            raise DataFormatError(f"{path.name}: file không phải UTF-8") from exc
        if not isinstance(data, list):
            raise DataFormatError(f"{path.name}: cần một mảng bản ghi ở cấp ngoài cùng")
        if not data:
            raise EmptyDatasetError(f"{path.name}: mảng bản ghi rỗng")
        columns: list[str] = []
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise DataFormatError(f"{path.name}: phần tử thứ {i + 1} không phải đối tượng JSON")
            for key, value in record.items():
                if isinstance(value, (dict, list)):
                    raise DataFormatError(f"{path.name}: bản ghi {i + 1}, trường {key!r} lồng nhau")
                if key not in columns:
                    columns.append(key)
        # Bản ghi thiếu trường nào thì trường đó coi là giá trị thiếu
        records = [tuple(record.get(c) for c in columns) for record in data]
        return build_dataset(path.name, columns, records)
