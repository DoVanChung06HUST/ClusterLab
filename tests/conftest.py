import numpy as np
import pytest

from clusterlab.shared.exceptions import ResultNotFoundError
from clusterlab.shared.interfaces import ResultRepository
from clusterlab.shared.models import ClusteringResult, DataRow, Dataset, Feature, FeatureType, PreparedDataset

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


class DictResultRepository(ResultRepository):
    """Kho kết quả đơn giản dùng cho test controller."""

    def __init__(self) -> None:
        self._results: dict[str, ClusteringResult] = {}

    def save(self, result: ClusteringResult) -> None:
        self._results[result.run_id] = result

    def get(self, run_id: str) -> ClusteringResult:
        if run_id not in self._results:
            raise ResultNotFoundError(f"Không có lần chạy {run_id!r}")
        return self._results[run_id]

    def list_all(self) -> list[ClusteringResult]:
        return list(self._results.values())



@pytest.fixture
def small_dataset() -> Dataset:
    """5 dòng: dòng 2 thiếu x, dòng 3 có y không hợp lệ, dòng 5 trùng dòng 1; cột c hằng."""
    features = [
        Feature("ten", FeatureType.TEXT),
        Feature("x"),
        Feature("y"),
        Feature("c"),
    ]
    rows = [
        DataRow(1, ("a", 1.0, 10.0, 7.0)),
        DataRow(2, ("b", None, 20.0, 7.0)),
        DataRow(3, ("c", 3.0, "abc", 7.0)),
        DataRow(4, ("d", 5.0, 40.0, 7.0)),
        DataRow(5, ("e", 1.0, 10.0, 7.0)),
    ]
    return Dataset("small", features, rows)
