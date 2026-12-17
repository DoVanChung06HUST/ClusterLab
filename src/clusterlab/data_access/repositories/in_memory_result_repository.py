"""Lưu kết quả phân cụm trong bộ nhớ theo run_id."""

from __future__ import annotations

from clusterlab.shared.exceptions import ResultNotFoundError
from clusterlab.shared.interfaces import ResultRepository
from clusterlab.shared.models import ClusteringResult


class InMemoryResultRepository(ResultRepository):
    def __init__(self) -> None:
        self._results: dict[str, ClusteringResult] = {}

    def save(self, result: ClusteringResult) -> None:
        self._results[result.run_id] = result

    def get(self, run_id: str) -> ClusteringResult:
        try:
            return self._results[run_id]
        except KeyError:
            raise ResultNotFoundError(f"Không có lần chạy {run_id!r}") from None

    def list_all(self) -> list[ClusteringResult]:
        return list(self._results.values())

    def __len__(self) -> int:
        return len(self._results)
