"""Cấu hình một lần chạy K-Means (BR10, BR11).

n_init: số lần khởi tạo độc lập; engine giữ lần có WCSS nhỏ nhất.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from clusterlab.shared.exceptions.clustering_errors import InvalidConfigError

INIT_RANDOM = "random"
INIT_KMEANS_PLUS_PLUS = "kmeans++"
INIT_MAXIMIN = "maximin"
SUPPORTED_INIT_METHODS = (INIT_RANDOM, INIT_KMEANS_PLUS_PLUS, INIT_MAXIMIN)
MAX_N_INIT = 100


def _is_int(value) -> bool:
    # bool là lớp con của int nên phải loại riêng
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(frozen=True)
class KMeansConfig:
    k: int
    init_method: str = INIT_KMEANS_PLUS_PLUS
    max_iter: int = 300
    tolerance: float = 1e-4
    seed: Optional[int] = None
    n_init: int = 1

    def __post_init__(self) -> None:
        if not _is_int(self.k) or self.k < 1:
            raise InvalidConfigError("k phải là số nguyên dương")
        if self.init_method not in SUPPORTED_INIT_METHODS:
            raise InvalidConfigError(
                f"Phương pháp khởi tạo không hợp lệ: {self.init_method!r}"
            )
        if not _is_int(self.max_iter) or self.max_iter < 1:
            raise InvalidConfigError("max_iter phải là số nguyên dương")
        if isinstance(self.tolerance, bool) or not isinstance(self.tolerance, (int, float)):
            raise InvalidConfigError("tolerance phải là số thực")
        if not math.isfinite(self.tolerance) or self.tolerance < 0:
            raise InvalidConfigError("tolerance phải hữu hạn và không âm")
        if self.seed is not None and (not _is_int(self.seed) or self.seed < 0):
            raise InvalidConfigError("seed phải là số nguyên không âm hoặc None")
        if not _is_int(self.n_init) or not 1 <= self.n_init <= MAX_N_INIT:
            raise InvalidConfigError(f"n_init phải là số nguyên trong [1, {MAX_N_INIT}]")
