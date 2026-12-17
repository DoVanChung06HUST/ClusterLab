"""DataPreprocessor: phối hợp chọn đặc trưng, làm sạch và chuẩn hóa thành PreparedDataset."""

from __future__ import annotations

from typing import Mapping, Optional

import numpy as np

from clusterlab.business.preprocessing.data_cleaner import CleanedData, DataCleaner
from clusterlab.business.preprocessing.feature_selector import FeatureSelector
from clusterlab.business.preprocessing.scalers import Scaler, default_scalers
from clusterlab.shared.exceptions import DataError
from clusterlab.shared.models import (
    CleaningOptions,
    CleaningReport,
    Dataset,
    FeatureSelection,
    PreparedDataset,
    ScalingParameters,
    ScalingMethod,
    ScalingOptions,
)


class DataPreprocessor:
    def __init__(
        self,
        selector: Optional[FeatureSelector] = None,
        cleaner: Optional[DataCleaner] = None,
        scalers: Optional[Mapping[ScalingMethod, Scaler]] = None,
    ) -> None:
        self._selector = selector or FeatureSelector()
        self._cleaner = cleaner or DataCleaner()
        self._scalers = dict(scalers) if scalers is not None else default_scalers()

    @property
    def scaling_methods(self) -> tuple:
        return tuple(self._scalers)

    def select(self, dataset: Dataset, selection) -> FeatureSelection:
        return self._selector.select(dataset, selection)

    def clean(
        self, dataset: Dataset, options: CleaningOptions, selection: Optional[FeatureSelection] = None
    ) -> CleanedData:
        if selection is None:
            selection = FeatureSelection(dataset.numeric_feature_names)
        return self._cleaner.clean(dataset, self.select(dataset, selection), options)

    def normalize(
        self, X, options: ScalingOptions, feature_names=None
    ) -> tuple[np.ndarray, ScalingParameters]:
        X = np.asarray(X, dtype=float)
        if X.ndim != 2 or not X.size or not np.isfinite(X).all():
            raise DataError("Ma trận chuẩn hóa phải có hai chiều, khác rỗng và hữu hạn")
        if feature_names is None:
            feature_names = tuple(f"x{i + 1}" for i in range(X.shape[1]))
        scaler = self._scalers.get(options.method)
        if scaler is None:
            raise DataError(f"Chưa hỗ trợ chuẩn hóa {options.method.value!r}")
        params = scaler.fit(X, feature_names)
        return params.transform(X), params

    def prepare(
        self,
        dataset: Dataset,
        selection: FeatureSelection,
        cleaning: CleaningOptions,
        scaling: ScalingOptions,
    ) -> tuple[PreparedDataset, CleaningReport]:
        cleaned = self.clean(dataset, cleaning, selection)
        X, params = self.normalize(cleaned.X, scaling, selection.feature_names)
        prepared = PreparedDataset(
            X=X,
            row_ids=cleaned.row_ids,
            feature_names=selection.feature_names,
            scaling=params,
            source_name=dataset.name,
            source_version=dataset.version,
        )
        prepared.validate()
        return prepared, cleaned.report
