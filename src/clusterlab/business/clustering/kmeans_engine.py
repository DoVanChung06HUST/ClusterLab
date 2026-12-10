"""Cài đặt K-Means (thuật toán Lloyd) bằng NumPy.

Quy ước chỉ số: các phương thức tính toán (assign_labels, update_centroids,
handle_empty_clusters, compute_wcss) làm việc với chỉ số nội bộ 0..K-1.
Snapshot và ClusteringResult dùng nhãn công khai 1..K.
"""

from __future__ import annotations

import time
import uuid
from typing import Mapping, Optional

import numpy as np

from clusterlab.business.clustering import convergence
from clusterlab.business.clustering.initialization import default_initializers
from clusterlab.business.clustering.validation import (
    squared_distances,
    validate_k,
    validate_matrix,
)
from clusterlab.shared.exceptions import EmptyClusterError, InvalidConfigError
from clusterlab.shared.interfaces import CentroidInitializer, IterationObserver
from clusterlab.shared.models import (
    Centroid,
    Cluster,
    ClusterAssignment,
    ClusteringResult,
    IterationSnapshot,
    KMeansConfig,
    PreparedDataset,
    StopReason,
)


class KMeansEngine:
    def __init__(self, initializers: Optional[Mapping[str, CentroidInitializer]] = None) -> None:
        self._initializers = dict(initializers) if initializers is not None else default_initializers()
        self._observers: list[IterationObserver] = []

    # ---------- Observer ----------

    def subscribe(self, observer: IterationObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: IterationObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify(self, snapshot: IterationSnapshot) -> None:
        for observer in list(self._observers):
            observer.on_iteration(snapshot)

    # ---------- Vòng lặp chính ----------

    def fit(self, dataset: PreparedDataset, config: KMeansConfig) -> ClusteringResult:
        """Chạy K-Means n_init lần, giữ lần có WCSS cuối nhỏ nhất.

        Lần thứ 0 dùng rng = default_rng(seed), nên n_init = 1 cho đúng kết quả
        như trước. Các lần sau dùng seed con sinh từ SeedSequence(seed), vẫn tái
        lập được khi cố định seed. Khi n_init = 1, observer nhận snapshot ngay
        trong lúc lặp; khi n_init > 1, các lần thử chạy im lặng rồi lịch sử của
        lần tốt nhất được phát lại cho observer theo đúng thứ tự vòng lặp.
        """
        X = validate_matrix(dataset.X)
        validate_k(X, config.k)
        initializer = self._initializers.get(config.init_method)
        if initializer is None:
            raise InvalidConfigError(f"Chưa đăng ký bộ khởi tạo {config.init_method!r}")

        start = time.perf_counter()
        live = config.n_init == 1
        trials = []
        for rng in self._trial_rngs(config):
            trials.append(self._fit_once(X, config, initializer, rng, notify=live))
        trial_wcss = tuple(history[-1].wcss for history, _ in trials)
        best = int(np.argmin(trial_wcss))  # hòa thì lấy lần chạy sớm hơn
        history, stop_reason = trials[best]
        if not live:
            for snapshot in history:
                self._notify(snapshot)
        elapsed = time.perf_counter() - start
        return self._build_result(
            dataset, config, history, stop_reason, elapsed,
            trial_wcss if config.n_init > 1 else (), best,
        )

    @staticmethod
    def _trial_rngs(config: KMeansConfig):
        yield np.random.default_rng(config.seed)
        if config.n_init > 1:
            children = np.random.SeedSequence(config.seed).spawn(config.n_init - 1)
            for child in children:
                yield np.random.default_rng(child)

    def _fit_once(self, X, config, initializer, rng, notify: bool):
        k = config.k
        centroids = np.asarray(initializer.initialize(X, k, rng), dtype=float)
        if centroids.shape != (k, X.shape[1]):
            raise InvalidConfigError("Bộ khởi tạo trả về tâm sai kích thước")
        labels = self.assign_labels(X, centroids)
        labels, centroids = self.handle_empty_clusters(X, labels, centroids)
        history = [self._record(0, X, labels, centroids, notify)]

        stop_reason = StopReason.MAX_ITER_REACHED
        for t in range(1, config.max_iter + 1):
            new_centroids = self.update_centroids(X, labels, k)
            new_labels = self.assign_labels(X, new_centroids)
            new_labels, new_centroids = self.handle_empty_clusters(X, new_labels, new_centroids)
            history.append(self._record(t, X, new_labels, new_centroids, notify))

            reason = convergence.check_convergence(
                centroids, new_centroids, config.tolerance, labels, new_labels
            )
            labels, centroids = new_labels, new_centroids
            if reason is not None:
                stop_reason = reason
                break
        return history, stop_reason

    def _record(self, iteration: int, X, labels, centroids, notify: bool = True) -> IterationSnapshot:
        # Snapshot sao chép mảng nên lịch sử không bị các vòng sau ghi đè
        snapshot = IterationSnapshot(
            iteration=iteration,
            labels=labels + 1,
            centroids=centroids,
            wcss=self.compute_wcss(X, labels, centroids),
        )
        if notify:
            self._notify(snapshot)
        return snapshot

    def _build_result(
        self, dataset, config, history, stop_reason, elapsed, trial_wcss=(), best_trial=0
    ) -> ClusteringResult:
        final = history[-1]
        row_ids = dataset.row_ids
        clusters = []
        for j in range(config.k):
            members = tuple(row_ids[i] for i in np.flatnonzero(final.labels == j + 1))
            if not members:
                raise EmptyClusterError(f"Cụm {j + 1} rỗng ở trạng thái cuối")
            clusters.append(Cluster(j + 1, Centroid(j + 1, final.centroids[j]), members))
        assignments = tuple(
            ClusterAssignment(row_id, int(label)) for row_id, label in zip(row_ids, final.labels)
        )
        return ClusteringResult(
            run_id=uuid.uuid4().hex[:12],
            prepared_dataset=dataset,
            config=config,
            clusters=tuple(clusters),
            assignments=assignments,
            history=tuple(history),
            wcss=final.wcss,
            stop_reason=stop_reason,
            elapsed_time=elapsed,
            trial_wcss=tuple(float(w) for w in trial_wcss),
            best_trial=best_trial,
        )

    # ---------- Các bước tính toán ----------

    def assign_labels(self, X: np.ndarray, centroids: np.ndarray) -> np.ndarray:
        """BR12: gán tâm gần nhất theo Euclid; hòa thì chọn tâm có chỉ số nhỏ hơn."""
        return np.argmin(squared_distances(X, centroids), axis=1)

    def update_centroids(self, X: np.ndarray, labels: np.ndarray, k: int) -> np.ndarray:
        """BR13: tâm cụm là trung bình các điểm được gán. Cụm rỗng nhận NaN."""
        d = X.shape[1]
        sums = np.zeros((k, d))
        np.add.at(sums, labels, X)
        counts = np.bincount(labels, minlength=k).astype(float)
        centroids = np.full((k, d), np.nan)
        nonempty = counts > 0
        centroids[nonempty] = sums[nonempty] / counts[nonempty, None]
        return centroids

    def handle_empty_clusters(self, X: np.ndarray, labels: np.ndarray, centroids: np.ndarray):
        """BR14: mỗi cụm rỗng nhận điểm xa tâm của nó nhất, lấy từ cụm còn hơn 1 điểm.

        Điểm đó trở thành tâm mới của cụm rỗng. Chính sách tất định, không dùng
        rng. Vòng có tái khởi tạo có thể làm WCSS tăng.
        """
        labels = labels.copy()
        centroids = centroids.copy()
        k = centroids.shape[0]
        counts = np.bincount(labels, minlength=k)
        for j in np.flatnonzero(counts == 0):
            own = centroids[labels]
            d2 = np.einsum("ij,ij->i", X - own, X - own)
            movable = counts[labels] > 1
            d2[~movable] = -1.0
            p = int(np.argmax(d2))
            if d2[p] <= 0:
                raise EmptyClusterError(
                    f"Không tái khởi tạo được cụm rỗng {j + 1}: không còn điểm phù hợp"
                )
            counts[labels[p]] -= 1
            labels[p] = j
            counts[j] = 1
            centroids[j] = X[p]
        return labels, centroids

    def compute_wcss(self, X: np.ndarray, labels: np.ndarray, centroids: np.ndarray) -> float:
        diff = X - centroids[labels]
        return float(np.einsum("ij,ij->", diff, diff))

    def check_convergence(self, old: np.ndarray, new: np.ndarray, tolerance: float) -> bool:
        return convergence.max_centroid_shift(old, new) <= tolerance
