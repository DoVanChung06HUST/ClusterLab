import math

import numpy as np
import pytest

from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models import IterationSnapshot, KMeansConfig, PreparedDataset


@pytest.mark.parametrize(
    "kwargs",
    [
        {"k": 0},
        {"k": -1},
        {"k": 2.0},
        {"k": True},
        {"k": 2, "max_iter": 0},
        {"k": 2, "tolerance": -1e-3},
        {"k": 2, "tolerance": math.nan},
        {"k": 2, "tolerance": math.inf},
        {"k": 2, "init_method": "abc"},
        {"k": 2, "seed": -5},
    ],
)
def test_config_rejects_invalid_values(kwargs):
    with pytest.raises(InvalidConfigError):
        KMeansConfig(**kwargs)


def test_config_accepts_valid_values():
    cfg = KMeansConfig(k=3, init_method="random", max_iter=10, tolerance=0, seed=42)
    assert cfg.k == 3 and cfg.tolerance == 0


def test_snapshot_arrays_are_independent_and_readonly():
    labels = np.array([1, 2, 1])
    centroids = np.array([[0.0, 0.0], [1.0, 1.0]])
    snap = IterationSnapshot(0, labels, centroids, 1.5)
    labels[0] = 2
    centroids[0, 0] = 99
    assert snap.labels[0] == 1 and snap.centroids[0, 0] == 0.0
    with pytest.raises(ValueError):
        snap.labels[0] = 5


def test_prepared_dataset_checks_shapes():
    with pytest.raises(ValueError):
        PreparedDataset(X=np.zeros((3, 2)), row_ids=(1, 2), feature_names=("a", "b"))
    with pytest.raises(ValueError):
        PreparedDataset(X=np.zeros((2, 2)), row_ids=(1, 2), feature_names=("a", "a"))
