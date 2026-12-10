"""Kết quả khảo sát số cụm bằng Elbow Method (UC10)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ElbowPoint:
    k: int
    wcss: float
    run_id: str


@dataclass(frozen=True)
class ElbowResult:
    points: tuple
    suggested_k: Optional[int]  # None khi không có điểm gãy rõ ràng
    runs: tuple
