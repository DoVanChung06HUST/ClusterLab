import numpy as np
import pytest

from clusterlab.business.clustering import KMeansEngine
from clusterlab.shared.exceptions import EmptyClusterError, InvalidConfigError, InvalidDataError
from clusterlab.shared.interfaces import CentroidInitializer, IterationObserver
from clusterlab.shared.models import KMeansConfig, PreparedDataset, StopReason

from conftest import make_blobs


class RecordingObserver(IterationObserver):
    def __init__(self):
        self.snapshots = []

    def on_iteration(self, snapshot):
        self.snapshots.append(snapshot)


class FixedInitializer(CentroidInitializer):
    """Chiến lược khởi tạo cố định, dùng để kiểm tra khả năng thay thế Strategy."""

    def __init__(self, centroids):
        self.centroids = np.asarray(centroids, dtype=float)

    def initialize(self, X, k, rng):
        return self.centroids.copy()


@pytest.mark.parametrize("method", ["random", "kmeans++", "maximin"])
@pytest.mark.parametrize("seed", range(10))
def test_six_points_wcss_is_16_over_3(six_points, method, seed):
    result = KMeansEngine().fit(six_points, KMeansConfig(k=2, init_method=method, seed=seed))
    assert result.wcss == pytest.approx(16 / 3)
    # Nhãn có thể hoán vị, nên so sánh theo tập phân hoạch
    groups = {frozenset(c.row_ids) for c in result.clusters}
    assert groups == {frozenset("ABC"), frozenset("DEF")}
    centroids = sorted(map(tuple, result.centroids))
    assert centroids[0] == pytest.approx((4 / 3, 2))
    assert centroids[1] == pytest.approx((20 / 3, 5))
    assert result.converged


def test_labels_are_public_1_to_k(three_blobs):
    result = KMeansEngine().fit(three_blobs, KMeansConfig(k=3, seed=1))
    assert set(np.unique(result.labels)) == {1, 2, 3}
    assert len(result.assignments) == three_blobs.n_samples
    assert sum(c.size for c in result.clusters) == three_blobs.n_samples
    for a, label in zip(result.assignments, result.labels):
        assert a.cluster_id == label


def test_snapshot_wcss_matches_its_labels_and_centroids(three_blobs):
    engine = KMeansEngine()
    result = engine.fit(three_blobs, KMeansConfig(k=3, init_method="random", seed=3))
    for snap in result.history:
        assert snap.wcss == pytest.approx(
            engine.compute_wcss(three_blobs.X, snap.labels - 1, snap.centroids)
        )
    assert result.wcss == result.history[-1].wcss


@pytest.mark.parametrize("seed", range(10))
def test_wcss_never_increases_without_empty_clusters(seed):
    X = make_blobs([[0, 0], [4, 0], [2, 3], [6, 4]], n_per_center=30, spread=1.2, seed=seed)
    ds = PreparedDataset.from_array(X)
    result = KMeansEngine().fit(ds, KMeansConfig(k=4, init_method="random", seed=seed))
    w = [s.wcss for s in result.history]
    assert all(b <= a + 1e-9 for a, b in zip(w, w[1:]))


def test_observer_receives_every_snapshot_and_history_is_same(three_blobs):
    cfg = KMeansConfig(k=3, init_method="random", seed=5)
    engine = KMeansEngine()
    observer = RecordingObserver()
    engine.subscribe(observer)
    with_obs = engine.fit(three_blobs, cfg)
    engine.unsubscribe(observer)
    without_obs = engine.fit(three_blobs, cfg)

    assert [s.iteration for s in observer.snapshots] == list(range(len(with_obs.history)))
    assert len(observer.snapshots) == len(without_obs.history)
    for a, b in zip(with_obs.history, without_obs.history):
        assert np.array_equal(a.labels, b.labels)
        assert np.array_equal(a.centroids, b.centroids)


def test_unsubscribed_observer_gets_nothing(six_points):
    engine = KMeansEngine()
    observer = RecordingObserver()
    engine.subscribe(observer)
    engine.unsubscribe(observer)
    engine.fit(six_points, KMeansConfig(k=2, seed=0))
    assert observer.snapshots == []


def test_same_seed_reproduces_result(three_blobs):
    cfg = KMeansConfig(k=3, init_method="kmeans++", seed=123)
    a = KMeansEngine().fit(three_blobs, cfg)
    b = KMeansEngine().fit(three_blobs, cfg)
    assert np.array_equal(a.labels, b.labels)
    assert np.array_equal(a.centroids, b.centroids)
    assert a.run_id != b.run_id


def test_strategy_can_be_replaced(six_points):
    # Tâm ban đầu là A và B: cần hơn 1 vòng để tách đúng hai cụm
    engine = KMeansEngine({"random": FixedInitializer([[1, 1], [1, 3]])})
    result = engine.fit(six_points, KMeansConfig(k=2, init_method="random"))
    assert np.array_equal(result.history[0].centroids, [[1, 1], [1, 3]])
    assert result.n_iter > 1
    assert result.wcss == pytest.approx(16 / 3)


def test_unregistered_init_method_rejected(six_points):
    engine = KMeansEngine({"random": FixedInitializer([[1, 1], [1, 3]])})
    with pytest.raises(InvalidConfigError):
        engine.fit(six_points, KMeansConfig(k=2, init_method="kmeans++"))


def test_max_iter_stop_is_not_converged(six_points):
    engine = KMeansEngine({"random": FixedInitializer([[1, 1], [1, 3]])})
    result = engine.fit(six_points, KMeansConfig(k=2, init_method="random", max_iter=1))
    assert result.stop_reason is StopReason.MAX_ITER_REACHED
    assert not result.converged
    assert result.n_iter == 1


def test_large_tolerance_stops_when_labels_still_change(six_points):
    # Tâm đầu (1,1), (1,3): vòng 1 tâm dịch chuyển khoảng 4,5 đơn vị, nhãn vẫn đổi
    engine = KMeansEngine({"random": FixedInitializer([[1, 1], [1, 3]])})
    result = engine.fit(six_points, KMeansConfig(k=2, init_method="random", tolerance=10.0))
    assert result.stop_reason is StopReason.TOLERANCE_REACHED
    assert result.converged and result.n_iter == 1


def test_labels_unchanged_takes_priority_over_tolerance(six_points):
    engine = KMeansEngine({"random": FixedInitializer([[4 / 3, 2], [20 / 3, 5]])})
    result = engine.fit(six_points, KMeansConfig(k=2, init_method="random", tolerance=10.0))
    assert result.stop_reason is StopReason.LABELS_UNCHANGED


def test_tie_goes_to_lower_index():
    engine = KMeansEngine()
    X = np.array([[1.0, 0.0]])
    C = np.array([[0.0, 0.0], [2.0, 0.0]])
    assert engine.assign_labels(X, C)[0] == 0


def test_handle_empty_cluster_moves_farthest_point():
    engine = KMeansEngine()
    X = np.array([[0.0], [1.0], [10.0]])
    labels = np.array([0, 0, 0])
    centroids = np.array([[0.0], [100.0]])
    new_labels, new_centroids = engine.handle_empty_clusters(X, labels, centroids)
    assert list(new_labels) == [0, 0, 1]
    assert new_centroids[1, 0] == 10.0
    # Mảng đầu vào không bị sửa
    assert list(labels) == [0, 0, 0]


def test_handle_empty_cluster_fails_when_impossible():
    engine = KMeansEngine()
    X = np.array([[0.0], [0.0]])
    with pytest.raises(EmptyClusterError):
        engine.handle_empty_clusters(X, np.array([0, 0]), np.array([[0.0], [5.0]]))


def test_empty_cluster_during_run_is_recovered():
    # Tâm thứ ba ở rất xa nên cụm 3 rỗng ngay sau lần gán đầu tiên
    X = np.array([[0, 0], [0, 1], [1, 0], [10, 10], [10, 11], [11, 10]], dtype=float)
    engine = KMeansEngine({"random": FixedInitializer([[0, 0], [10, 10], [500, 500]])})
    result = engine.fit(PreparedDataset.from_array(X), KMeansConfig(k=3, init_method="random"))
    assert all(c.size > 0 for c in result.clusters)
    assert len(result.clusters) == 3


def test_k_one_gives_global_mean(six_points):
    result = KMeansEngine().fit(six_points, KMeansConfig(k=1, seed=0))
    assert np.allclose(result.centroids[0], six_points.X.mean(axis=0))


def test_invalid_k_and_data_rejected(six_points):
    with pytest.raises(InvalidConfigError):
        KMeansEngine().fit(six_points, KMeansConfig(k=7))
    bad = PreparedDataset.from_array([[0.0, np.inf], [1.0, 1.0]])
    with pytest.raises(InvalidDataError):
        KMeansEngine().fit(bad, KMeansConfig(k=1))
