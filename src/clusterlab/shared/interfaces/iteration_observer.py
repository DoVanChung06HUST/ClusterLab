"""Interface nhận trạng thái sau mỗi vòng lặp (Observer)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from clusterlab.shared.models.iteration_snapshot import IterationSnapshot


class IterationObserver(ABC):
    @abstractmethod
    def on_iteration(self, snapshot: IterationSnapshot) -> None:
        ...
