import numpy as np
import pytest

from clusterlab.shared.models import PreparedDataset

SIX_POINTS = np.array([[1, 1], [1, 3], [2, 2], [6, 5], [7, 4], [7, 6]], dtype=float)


@pytest.fixture
def six_points() -> PreparedDataset:
    return PreparedDataset.from_array(SIX_POINTS, row_ids=list("ABCDEF"))


def make_blobs(centers, n_per_center=40, spread=0.5, seed=0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    centers = np.asarray(centers, dtype=float)
    parts = [c + spread * rng.standard_normal((n_per_center, centers.shape[1])) for c in centers]
    return np.vstack(parts)


@pytest.fixture
def three_blobs() -> PreparedDataset:
    return PreparedDataset.from_array(make_blobs([[0, 0], [10, 0], [5, 9]]))
