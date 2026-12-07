"""Đánh giá phân cụm: WCSS và hệ số Silhouette (UC11, BR15)."""

from __future__ import annotations

from typing import Optional

import numpy as np

from clusterlab.business.clustering.validation import validate_matrix
from clusterlab.shared.models import ClusteringResult, EvaluationResult


class ClusterEvaluator:
    def compute_wcss(self, X: np.ndarray, labels: np.ndarray, centroids: np.ndarray) -> float:
        """labels dùng nhãn công khai 1..K, centroids[j-1] là tâm cụm j."""
        X = np.asarray(X, dtype=float)
        idx = np.asarray(labels, dtype=int) - 1
        diff = X - np.asarray(centroids, dtype=float)[idx]
        return float(np.einsum("ij,ij->", diff, diff))

    def compute_silhouette(self, X: np.ndarray, labels: np.ndarray) -> tuple[Optional[float], Optional[str]]:
        """Silhouette trung bình theo khoảng cách Euclid.

        s(i) = (b(i) - a(i)) / max(a(i), b(i)); điểm thuộc cụm một phần tử có s(i) = 0.
        Chỉ xác định khi số nhãn phân biệt nằm trong [2, n-1]; ngoài khoảng đó
        trả (None, lý do).
        """
        X = validate_matrix(X)
        labels = np.asarray(labels)
        n = X.shape[0]
        uniq, inv = np.unique(labels, return_inverse=True)
        n_labels = uniq.size
        if n_labels < 2:
            return None, f"Silhouette không xác định: chỉ có {n_labels} cụm (cần ít nhất 2)"
        if n_labels > n - 1:
            return None, f"Silhouette không xác định: {n_labels} cụm với {n} điểm (cần tối đa n - 1)"

        diff = X[:, None, :] - X[None, :, :]
        dist = np.sqrt(np.einsum("ijk,ijk->ij", diff, diff))
        counts = np.bincount(inv, minlength=n_labels)
        # sums[i, c] = tổng khoảng cách từ điểm i tới các điểm của cụm c
        sums = np.zeros((n, n_labels))
        for c in range(n_labels):
            sums[:, c] = dist[:, inv == c].sum(axis=1)

        own = inv
        own_count = counts[own]
        a = np.where(own_count > 1, sums[np.arange(n), own] / np.maximum(own_count - 1, 1), 0.0)
        mean_other = sums / counts[None, :]
        mean_other[np.arange(n), own] = np.inf
        b = mean_other.min(axis=1)

        denom = np.maximum(a, b)
        s = np.where((own_count > 1) & (denom > 0), (b - a) / np.where(denom > 0, denom, 1.0), 0.0)
        return float(s.mean()), None

    def evaluate(self, result: ClusteringResult) -> EvaluationResult:
        X = result.prepared_dataset.X
        wcss = self.compute_wcss(X, result.labels, result.centroids)
        silhouette, reason = self.compute_silhouette(X, result.labels)
        return EvaluationResult(run_id=result.run_id, wcss=wcss, silhouette=silhouette, reason=reason)
