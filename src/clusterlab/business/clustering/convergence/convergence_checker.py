"""Điều kiện dừng của vòng lặp Lloyd."""

from __future__ import annotations

from typing import Optional

import numpy as np

from clusterlab.shared.models import StopReason


def max_centroid_shift(old: np.ndarray, new: np.ndarray) -> float:
    return float(np.max(np.linalg.norm(new - old, axis=1)))


def check_convergence(
    old_centroids: np.ndarray,
    new_centroids: np.ndarray,
    tolerance: float,
    old_labels: Optional[np.ndarray] = None,
    new_labels: Optional[np.ndarray] = None,
) -> Optional[StopReason]:
    """Trả lý do dừng nếu đã hội tụ, ngược lại None.

    Ưu tiên tiêu chí nhãn không đổi, sau đó tới dịch chuyển tâm lớn nhất <= tolerance.
    """
    if old_labels is not None and new_labels is not None and np.array_equal(old_labels, new_labels):
        return StopReason.LABELS_UNCHANGED
    if max_centroid_shift(old_centroids, new_centroids) <= tolerance:
        return StopReason.TOLERANCE_REACHED
    return None
