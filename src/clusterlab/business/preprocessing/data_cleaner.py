"""Làm sạch các cột đã chọn: phát hiện ô thiếu/không hợp lệ, xử lý, bỏ trùng (UC03).

BR03: chỉ giữ giá trị số hữu hạn. BR04: ô thiếu hoặc không hợp lệ phải
được xử lý (bỏ dòng hoặc điền) trước khi phân cụm. BR02: phải còn ít nhất
một dòng.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from clusterlab.shared.exceptions import EmptyDatasetError, InvalidDataError
from clusterlab.shared.models import (
    CleaningOptions,
    CleaningReport,
    Dataset,
    FeatureSelection,
    MissingValueStrategy,
)


@dataclass(frozen=True)
class CleanedData:
    X: np.ndarray
    row_ids: tuple
    report: CleaningReport


class DataCleaner:
    def clean(self, dataset: Dataset, selection: FeatureSelection, options: CleaningOptions) -> CleanedData:
        cols = [dataset.column_index(n) for n in selection.feature_names]
        rows = dataset.rows
        if not rows:
            raise EmptyDatasetError("Bộ dữ liệu không có dòng nào")
        X = np.empty((len(rows), len(cols)))
        missing = invalid = 0
        for i, row in enumerate(rows):
            for k, j in enumerate(cols):
                value = row.values[j]
                if value is None:
                    missing += 1
                    X[i, k] = np.nan
                elif isinstance(value, float) and math.isfinite(value):
                    X[i, k] = value
                else:  # chuỗi không đổi được hoặc NaN/Inf
                    invalid += 1
                    X[i, k] = np.nan
        row_ids = np.array([r.row_id for r in rows])

        bad = np.isnan(X)
        dropped = imputed = 0
        if options.missing_strategy is MissingValueStrategy.DROP_ROW:
            keep = ~bad.any(axis=1)
            dropped = int((~keep).sum())
            X, row_ids = X[keep], row_ids[keep]
        else:
            stat = np.nanmean if options.missing_strategy is MissingValueStrategy.FILL_MEAN else np.nanmedian
            for k, name in enumerate(selection.feature_names):
                col_bad = bad[:, k]
                if col_bad.all():
                    raise InvalidDataError(f"Cột {name!r} không có giá trị số hợp lệ nào để điền")
                if col_bad.any():
                    X[col_bad, k] = stat(X[:, k])
                    imputed += int(col_bad.sum())

        duplicates = 0
        if options.drop_duplicates and len(X):
            _, first = np.unique(X, axis=0, return_index=True)
            keep_idx = np.sort(first)  # giữ lần xuất hiện đầu, đúng thứ tự cũ
            duplicates = len(X) - len(keep_idx)
            X, row_ids = X[keep_idx], row_ids[keep_idx]

        if len(X) == 0:
            raise EmptyDatasetError("Sau khi làm sạch không còn dòng nào")
        report = CleaningReport(
            rows_before=len(rows),
            rows_after=len(X),
            missing_values=missing,
            invalid_values=invalid,
            rows_dropped=dropped,
            values_imputed=imputed,
            duplicates_removed=duplicates,
        )
        return CleanedData(X=X, row_ids=tuple(int(r) for r in row_ids), report=report)
