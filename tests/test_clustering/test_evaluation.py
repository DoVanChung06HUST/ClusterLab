import numpy as np
import pytest

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.evaluation import ClusterEvaluator, ElbowAnalyzer
from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models import KMeansConfig, PreparedDataset

from conftest import SIX_POINTS


def naive_silhouette(X, labels):
    """Cài đặt trực tiếp theo định nghĩa, dùng làm đối chứng."""
    n = len(X)
    s = []
    for i in range(n):
        same = [j for j in range(n) if labels[j] == labels[i] and j != i]
        if not same:
            s.append(0.0)
            continue
        a = np.mean([np.linalg.norm(X[i] - X[j]) for j in same])
        b = min(
            np.mean([np.linalg.norm(X[i] - X[j]) for j in range(n) if labels[j] == c])
            for c in set(labels) if c != labels[i]
        )
        s.append((b - a) / max(a, b))
    return float(np.mean(s))


def test_wcss_of_six_points():
    labels = np.array([1, 1, 1, 2, 2, 2])
    centroids = np.array([[4 / 3, 2], [20 / 3, 5]])
    assert ClusterEvaluator().compute_wcss(SIX_POINTS, labels, centroids) == pytest.approx(16 / 3)


@pytest.mark.parametrize("seed", range(5))
def test_silhouette_matches_definition(seed):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(30, 3))
    labels = rng.integers(1, 5, size=30)
    labels[:4] = [1, 2, 3, 4]
    value, reason = ClusterEvaluator().compute_silhouette(X, labels)
    assert reason is None
    assert value == pytest.approx(naive_silhouette(X, list(labels)))


@pytest.mark.parametrize("chunk", [1, 7, 64, 5000])
def test_silhouette_same_for_any_chunk_size(chunk):
    rng = np.random.default_rng(3)
    X = rng.normal(size=(200, 4))
    labels = rng.integers(1, 4, size=200)
    full, _ = ClusterEvaluator(chunk_size=10_000).compute_silhouette(X, labels)
    value, _ = ClusterEvaluator(chunk_size=chunk).compute_silhouette(X, labels)
    assert value == pytest.approx(full, abs=1e-10)


def test_invalid_chunk_size_rejected():
    with pytest.raises(ValueError):
        ClusterEvaluator(chunk_size=0)


def test_silhouette_sample_larger_than_data_is_exact():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(50, 2))
    labels = rng.integers(1, 3, size=50)
    full, _ = ClusterEvaluator().compute_silhouette(X, labels)
    value, _ = ClusterEvaluator(sample_size=50).compute_silhouette(X, labels)
    assert value == full


def test_silhouette_sample_is_close_and_reproducible():
    rng = np.random.default_rng(5)
    centers = np.array([[0, 0], [8, 0], [0, 8]])
    X = np.vstack([rng.normal(c, 1.0, size=(400, 2)) for c in centers])
    labels = np.repeat([1, 2, 3], 400)
    full, _ = ClusterEvaluator().compute_silhouette(X, labels)
    a, _ = ClusterEvaluator(sample_size=300, seed=1).compute_silhouette(X, labels)
    b, _ = ClusterEvaluator(sample_size=300, seed=1).compute_silhouette(X, labels)
    assert a == b
    assert a == pytest.approx(full, abs=0.03)


def test_invalid_sample_size_rejected():
    with pytest.raises(ValueError):
        ClusterEvaluator(sample_size=2)


def test_silhouette_singleton_cluster_counts_as_zero():
    X = np.array([[0.0], [1.0], [10.0]])
    value, _ = ClusterEvaluator().compute_silhouette(X, np.array([1, 1, 2]))
    assert value == pytest.approx(naive_silhouette(X, [1, 1, 2]))


def test_silhouette_not_defined_cases():
    ev = ClusterEvaluator()
    value, reason = ev.compute_silhouette(SIX_POINTS, np.ones(6, dtype=int))
    assert value is None and reason
    value, reason = ev.compute_silhouette(SIX_POINTS, np.arange(1, 7))
    assert value is None and reason


def test_evaluate_links_run_id(six_points):
    result = KMeansEngine().fit(six_points, KMeansConfig(k=2, seed=0))
    ev = ClusterEvaluator().evaluate(result)
    assert ev.run_id == result.run_id
    assert ev.wcss == pytest.approx(16 / 3)
    assert ev.silhouette == pytest.approx(naive_silhouette(SIX_POINTS, list(result.labels)))


def test_evaluate_k1_gives_na(six_points):
    result = KMeansEngine().fit(six_points, KMeansConfig(k=1, seed=0))
    ev = ClusterEvaluator().evaluate(result)
    assert ev.silhouette is None and ev.silhouette_text == "N/A"


def test_elbow_finds_three_blobs(three_blobs):
    res = ElbowAnalyzer().analyze(three_blobs, range(1, 8), KMeansConfig(k=1, seed=0))
    assert [p.k for p in res.points] == list(range(1, 8))
    assert res.suggested_k == 3
    assert [p.run_id for p in res.points] == [r.run_id for r in res.runs]
    assert all(r.config.seed == 0 for r in res.runs)


def test_detect_elbow_returns_none_for_straight_line():
    assert ElbowAnalyzer().detect_elbow([1, 2, 3, 4, 5], [50, 40, 30, 20, 10]) is None


def test_detect_elbow_on_known_curve():
    assert ElbowAnalyzer().detect_elbow([1, 2, 3, 4, 5, 6], [100, 50, 10, 8, 6, 5]) == 3


def test_elbow_rejects_bad_ranges(six_points):
    an = ElbowAnalyzer()
    with pytest.raises(InvalidConfigError):
        an.analyze(six_points, [1, 2], KMeansConfig(k=1))
    with pytest.raises(InvalidConfigError):
        an.analyze(six_points, [1, 2, 7], KMeansConfig(k=1))


def test_elbow_rows_mark_suggested_k(three_blobs):
    elbow = ElbowAnalyzer().analyze(three_blobs, range(1, 7), KMeansConfig(k=2, seed=0))
    rows = elbow.to_rows()
    assert [r[0] for r in rows] == list(range(1, 7))
    assert [r[1] for r in rows] == [p.wcss for p in elbow.points]
    assert [r[0] for r in rows if r[3]] == [elbow.suggested_k]


@pytest.mark.parametrize("scale", [0.001, 1.0, 1e6])
def test_detect_elbow_ignores_wcss_scale(scale):
    ks = [1, 2, 3, 4, 5, 6]
    wcss = np.array([100.0, 40.0, 12.0, 10.0, 9.0, 8.5])
    assert ElbowAnalyzer().detect_elbow(ks, wcss * scale) == 3
