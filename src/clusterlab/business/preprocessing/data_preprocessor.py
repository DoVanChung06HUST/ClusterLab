"""Chọn đặc trưng, loại dòng thiếu và chuẩn hóa, tạo PreparedDataset.

BẢN DEMO: tiền xử lý thuộc phần của Duy. Ở đây chỉ cài tối thiểu theo BR02,
BR03, BR04, BR06, BR07 để GUI demo chạy đủ luồng.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

import numpy as np
import pandas as pd

from clusterlab.shared.exceptions import InvalidDataError
from clusterlab.shared.models import PreparedDataset

SCALING_METHODS = ("none", "zscore", "minmax")


@dataclass(frozen=True)
class PreparationReport:
    rows_in: int
    rows_dropped: int
    scaling: str


class DataPreprocessor:
    @staticmethod
    def numeric_columns(df: pd.DataFrame) -> list[str]:
        """Các cột mà mọi giá trị khác rỗng đều chuyển được thành số."""
        cols = []
        for col in df.columns:
            raw = df[col]
            converted = pd.to_numeric(raw, errors="coerce")
            if converted.notna().any() and converted.notna().sum() == raw.notna().sum():
                cols.append(str(col))
        return cols

    def prepare(
        self,
        df: pd.DataFrame,
        features: Sequence[str],
        scaling: str = "zscore",
        row_id_column: Optional[str] = None,
    ) -> tuple[PreparedDataset, PreparationReport]:
        features = list(features)
        if not features:
            raise InvalidDataError("Cần chọn ít nhất một đặc trưng")
        if len(set(features)) != len(features):
            raise InvalidDataError("Đặc trưng bị chọn trùng")
        missing = [f for f in features if f not in df.columns]
        if missing:
            raise InvalidDataError(f"Không có cột: {missing}")
        if scaling not in SCALING_METHODS:
            raise InvalidDataError(f"Phương pháp chuẩn hóa không hợp lệ: {scaling!r}")

        values = df[features].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        keep = np.all(np.isfinite(values), axis=1)
        if not keep.any():
            raise InvalidDataError("Sau khi loại dòng thiếu/không hợp lệ không còn dòng nào")
        X = values[keep]
        if row_id_column is not None:
            row_ids = df[row_id_column].to_numpy()[keep].tolist()
        else:
            row_ids = (np.flatnonzero(keep) + 1).tolist()  # số thứ tự dòng trong file

        X, info = self._scale(X, scaling)
        dataset = PreparedDataset(
            X=X, row_ids=tuple(row_ids), feature_names=tuple(features), scaling_info=info
        )
        report = PreparationReport(len(df), int((~keep).sum()), scaling)
        return dataset, report

    @staticmethod
    def _scale(X: np.ndarray, method: str):
        if method == "none":
            return X, {"method": "none"}
        if method == "zscore":
            center = X.mean(axis=0)
            spread = X.std(axis=0)
        else:
            center = X.min(axis=0)
            spread = X.max(axis=0) - center
        # BR07: cột hằng có spread = 0, đưa về 0 thay vì chia cho 0
        safe = np.where(spread > 0, spread, 1.0)
        Z = np.where(spread > 0, (X - center) / safe, 0.0)
        return Z, {"method": method, "center": center, "scale": spread}
