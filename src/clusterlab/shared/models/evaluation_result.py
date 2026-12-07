"""Kết quả đánh giá một lần chạy (UC11)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class EvaluationResult:
    run_id: str
    wcss: float
    silhouette: Optional[float]
    reason: Optional[str] = None  # lý do khi silhouette là N/A (BR15)

    @property
    def silhouette_text(self) -> str:
        return "N/A" if self.silhouette is None else f"{self.silhouette:.4f}"
