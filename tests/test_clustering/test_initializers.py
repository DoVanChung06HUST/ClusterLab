import numpy as np
import pytest

from clusterlab.business.clustering.initialization import (
    KMeansPlusPlusInitializer,
    RandomInitializer,
)
from clusterlab.shared.exceptions import InvalidConfigError, InvalidDataError

from conftest import SIX_POINTS

INITIALIZERS = [RandomInitializer(), KMeansPlusPlusInitializer()]


@pytest.mark.parametrize("init", INITIALIZERS, ids=["random", "kmeans++"])
def test_returns_k_distinct_data_points(init):
    for seed in range(20):
        C = init.initialize(SIX_POINTS, 3, np.random.default_rng(seed))
        assert C.shape == (3, 2)
        assert np.unique(C, axis=0).shape[0] == 3
        for c in C:
            assert any(np.array_equal(c, x) for x in SIX_POINTS)


@pytest.mark.parametrize("init", INITIALIZERS, ids=["random", "kmeans++"])
def test_same_seed_same_centroids(init):
    a = init.initialize(SIX_POINTS, 2, np.random.default_rng(7))
    b = init.initialize(SIX_POINTS, 2, np.random.default_rng(7))
    assert np.array_equal(a, b)


@pytest.mark.parametrize("init", INITIALIZERS, ids=["random", "kmeans++"])
def test_duplicate_rows_never_give_duplicate_centroids(init):
    # 3 vector phân biệt, nhiều dòng trùng
    X = np.array([[0, 0]] * 10 + [[1, 1]] * 10 + [[5, 5]], dtype=float)
    for seed in range(30):
        C = init.initialize(X, 3, np.random.default_rng(seed))
        assert np.unique(C, axis=0).shape[0] == 3


@pytest.mark.parametrize("init", INITIALIZERS, ids=["random", "kmeans++"])
def test_k_larger_than_distinct_vectors_rejected(init):
    X = np.array([[0, 0], [0, 0], [1, 1]], dtype=float)
    with pytest.raises(InvalidConfigError):
        init.initialize(X, 3, np.random.default_rng(0))


@pytest.mark.parametrize("init", INITIALIZERS, ids=["random", "kmeans++"])
def test_non_finite_data_rejected(init):
    X = np.array([[0, 0], [np.nan, 1], [2, 2]])
    with pytest.raises(InvalidDataError):
        init.initialize(X, 2, np.random.default_rng(0))
