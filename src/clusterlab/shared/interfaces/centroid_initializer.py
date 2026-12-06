"""Interface chiến lược khởi tạo tâm (Strategy)."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class CentroidInitializer(ABC):
    """Hợp đồng: X hữu hạn, không rỗng; k không vượt số vector phân biệt.

    Trả về mảng k x d gồm các tâm không trùng tọa độ.
    """

    @abstractmethod
    def initialize(self, X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
        ...
