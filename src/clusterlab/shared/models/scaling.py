"""Tùy chọn và tham số chuẩn hóa (UC05, BR07)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np

from clusterlab.shared.models._array_utils import readonly_copy


class ScalingMethod(str, Enum):
    NONE = "none"
    ZSCORE = "zscore"
    MINMAX = "minmax"
    ROBUST = "robust"


@dataclass(frozen=True)
class ScalingOptions:
    method: ScalingMethod = ScalingMethod.ZSCORE

    def __post_init__(self) -> None:
        object.__setattr__(self, "method", ScalingMethod(self.method))


@dataclass(frozen=True)
class ScalingParameters:
    """z = (x - center) / scale theo từng cột; cột có scale = 0 được đưa về 0 (BR07).

    Biến đổi ngược luôn xác định: với cột hằng, mọi giá trị gốc bằng center.
    """

    method: ScalingMethod
    feature_names: tuple
    center: np.ndarray
    scale: np.ndarray

    def __post_init__(self) -> None:
        object.__setattr__(self, "method", ScalingMethod(self.method))
        object.__setattr__(self, "feature_names", tuple(self.feature_names))
        object.__setattr__(self, "center", readonly_copy(self.center, dtype=float))
        object.__setattr__(self, "scale", readonly_copy(self.scale, dtype=float))
        if not (self.center.shape == self.scale.shape == (len(self.feature_names),)):
            raise ValueError("center, scale phải có một giá trị cho mỗi đặc trưng")

    @classmethod
    def identity(cls, feature_names) -> "ScalingParameters":
        d = len(tuple(feature_names))
        return cls(ScalingMethod.NONE, tuple(feature_names), np.zeros(d), np.ones(d))

    @property
    def constant_columns(self) -> tuple:
        return tuple(n for n, s in zip(self.feature_names, self.scale) if s == 0)

    def transform(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        safe = np.where(self.scale > 0, self.scale, 1.0)
        return np.where(self.scale > 0, (X - self.center) / safe, 0.0)

    def inverse_transform(self, Z: np.ndarray) -> np.ndarray:
        Z = np.asarray(Z, dtype=float)
        return Z * self.scale + self.center
