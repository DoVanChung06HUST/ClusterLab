"""Interface bộ đọc dữ liệu (sản phẩm của Factory Method)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from clusterlab.shared.models.dataset import Dataset


class DatasetReader(ABC):
    @abstractmethod
    def read(self, path: Path) -> Dataset:
        ...
