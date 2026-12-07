"""DataPreprocessor: phối hợp chọn đặc trưng, làm sạch và chuẩn hóa thành PreparedDataset."""

from __future__ import annotations

from typing import Mapping, Optional

from clusterlab.business.preprocessing.data_cleaner import DataCleaner
from clusterlab.business.preprocessing.feature_selector import FeatureSelector
from clusterlab.business.preprocessing.scalers import Scaler, default_scalers
from clusterlab.shared.exceptions import DataError
from clusterlab.shared.models import (
    CleaningOptions,
    CleaningReport,
    Dataset,
    FeatureSelection,
    PreparedDataset,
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

    def select_features(self, dataset: Dataset, feature_names) -> FeatureSelection:
        return self._selector.select(dataset, feature_names)

    def preview_cleaning(
        self, dataset: Dataset, selection: FeatureSelection, options: CleaningOptions
    ) -> CleaningReport:
        selection = self._selector.select(dataset, selection)
        return self._cleaner.clean(dataset, selection, options).report

    def prepare(
        self,
        dataset: Dataset,
        selection: FeatureSelection,
        cleaning: CleaningOptions,
        scaling: ScalingOptions,
    ) -> tuple[PreparedDataset, CleaningReport]:
        selection = self._selector.select(dataset, selection)
        cleaned = self._cleaner.clean(dataset, selection, cleaning)
        scaler = self._scalers.get(scaling.method)
        if scaler is None:
            raise DataError(f"Chưa hỗ trợ chuẩn hóa {scaling.method.value!r}")
        params = scaler.fit(cleaned.X, selection.feature_names)
        prepared = PreparedDataset(
            X=params.transform(cleaned.X),
            row_ids=cleaned.row_ids,
            feature_names=selection.feature_names,
            scaling=params,
            source_name=dataset.name,
            source_version=dataset.version,
        )
        return prepared, cleaned.report
