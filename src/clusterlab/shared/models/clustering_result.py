"""Kết quả phân cụm: Centroid, Cluster, ClusterAssignment, ClusteringResult."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np

from clusterlab.shared.models._array_utils import readonly_copy
from clusterlab.shared.models.iteration_snapshot import IterationSnapshot
from clusterlab.shared.models.kmeans_config import KMeansConfig
from clusterlab.shared.models.prepared_dataset import PreparedDataset


class StopReason(str, Enum):
    LABELS_UNCHANGED = "labels_unchanged"
    TOLERANCE_REACHED = "tolerance_reached"
    MAX_ITER_REACHED = "max_iter_reached"

    @property
    def converged(self) -> bool:
        # Dừng vì hết max_iter không có nghĩa là đã hội tụ
        return self is not StopReason.MAX_ITER_REACHED


@dataclass(frozen=True)
class Centroid:
    cluster_id: int
    coordinates: np.ndarray

    def __post_init__(self) -> None:
        object.__setattr__(self, "coordinates", readonly_copy(self.coordinates, dtype=float))


@dataclass(frozen=True)
class Cluster:
    cluster_id: int
    centroid: Centroid
    row_ids: tuple

    @property
    def size(self) -> int:
        return len(self.row_ids)


@dataclass(frozen=True)
class ClusterAssignment:
    row_id: Any
    cluster_id: int


@dataclass(frozen=True)
class ClusteringResult:
    run_id: str
    prepared_dataset: PreparedDataset
    config: KMeansConfig
    clusters: tuple
    assignments: tuple
    history: tuple
    wcss: float
    stop_reason: StopReason
    elapsed_time: float
    # WCSS cuối của từng lần khởi tạo khi n_init > 1, theo thứ tự chạy
    trial_wcss: tuple = ()
    best_trial: int = 0

    @property
    def labels(self) -> np.ndarray:
        """Nhãn 1..K theo thứ tự dòng của X (lấy từ snapshot cuối)."""
        return self.history[-1].labels

    @property
    def centroids(self) -> np.ndarray:
        return self.history[-1].centroids

    @property
    def n_iter(self) -> int:
        return self.history[-1].iteration

    @property
    def converged(self) -> bool:
        return self.stop_reason.converged
