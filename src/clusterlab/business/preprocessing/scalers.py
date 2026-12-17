"""Các phương pháp chuẩn hóa (UC05).

Scaler là lớp cơ sở trừu tượng; lớp con chỉ cần định nghĩa cách tính center
và scale. Phần xử lý cột hằng (BR07) và tạo ScalingParameters nằm ở lớp
cơ sở nên mọi lớp con dùng chung.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence

import numpy as np

from clusterlab.shared.models import ScalingMethod, ScalingParameters


class Scaler(ABC):
    method: ScalingMethod

    def fit(self, X: np.ndarray, feature_names: Sequence[str]) -> ScalingParameters:
        X = np.asarray(X, dtype=float)
        center, scale = self._center_and_scale(X)
        scale = np.where(np.isclose(scale, 0.0), 0.0, scale)  # cột hằng -> scale 0 -> về 0
        return ScalingParameters(self.method, tuple(feature_names), center, scale)

    @abstractmethod
    def _center_and_scale(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        ...


class NoScaler(Scaler):
    method = ScalingMethod.NONE

    def fit(self, X: np.ndarray, feature_names: Sequence[str]) -> ScalingParameters:
        return ScalingParameters.identity(feature_names)

    def _center_and_scale(self, X):
        d = X.shape[1]
        return np.zeros(d), np.ones(d)


class StandardScaler(Scaler):
    method = ScalingMethod.ZSCORE

    def _center_and_scale(self, X):
        return X.mean(axis=0), X.std(axis=0)


class MinMaxScaler(Scaler):
    method = ScalingMethod.MINMAX

    def _center_and_scale(self, X):
        lo = X.min(axis=0)
        return lo, X.max(axis=0) - lo


class RobustScaler(Scaler):
    """Dùng trung vị và khoảng tứ phân vị, ít bị ảnh hưởng bởi ngoại lai."""

    method = ScalingMethod.ROBUST

    def _center_and_scale(self, X):
        q1, median, q3 = np.percentile(X, [25, 50, 75], axis=0)
        return median, q3 - q1


def default_scalers() -> dict[ScalingMethod, Scaler]:
    return {s.method: s for s in (NoScaler(), StandardScaler(), MinMaxScaler(), RobustScaler())}
