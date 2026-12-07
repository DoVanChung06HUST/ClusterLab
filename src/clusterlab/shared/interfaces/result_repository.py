"""Interface lưu trữ kết quả phân cụm theo run_id."""

from __future__ import annotations

from abc import ABC, abstractmethod

from clusterlab.shared.models.clustering_result import ClusteringResult


class ResultRepository(ABC):
    @abstractmethod
    def save(self, result: ClusteringResult) -> None:
        ...

    @abstractmethod
    def get(self, run_id: str) -> ClusteringResult:
        ...

    @abstractmethod
    def list_all(self) -> list[ClusteringResult]:
        ...
