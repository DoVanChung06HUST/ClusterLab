"""DataController tối thiểu cho GUI demo.

BẢN DEMO: DataController (UC01–UC06) thuộc phần của Duy; chưa có JSON,
chỉnh sửa, Undo/Redo, làm sạch chi tiết và xuất kết quả.
"""

from __future__ import annotations

from typing import Optional, Sequence

import pandas as pd

from clusterlab.business.preprocessing import DataPreprocessor, PreparationReport
from clusterlab.data_access.readers.csv_reader import CSVReader
from clusterlab.shared.exceptions import ControllerStateError
from clusterlab.shared.models import PreparedDataset


class DataController:
    def __init__(self, reader: CSVReader, preprocessor: DataPreprocessor) -> None:
        self._reader = reader
        self._preprocessor = preprocessor
        self._frame: Optional[pd.DataFrame] = None

    @property
    def frame(self) -> Optional[pd.DataFrame]:
        return self._frame

    def import_data(self, path) -> pd.DataFrame:
        self._frame = self._reader.read(path)
        return self._frame

    def numeric_columns(self) -> list[str]:
        return self._preprocessor.numeric_columns(self._require_frame())

    def prepare(self, features: Sequence[str], scaling: str) -> tuple[PreparedDataset, PreparationReport]:
        return self._preprocessor.prepare(self._require_frame(), features, scaling)

    def _require_frame(self) -> pd.DataFrame:
        if self._frame is None:
            raise ControllerStateError("Chưa nhập dữ liệu")
        return self._frame
