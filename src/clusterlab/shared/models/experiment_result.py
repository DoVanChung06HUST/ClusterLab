"""Kết quả so sánh thực nghiệm giữa nhiều lần chạy (UC12)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentResult:
    runs: tuple
    evaluations: tuple
    varied_parameter: str

    @property
    def values(self) -> tuple:
        """Giá trị của tham số khảo sát ở từng lần chạy."""
        return tuple(getattr(r.config, self.varied_parameter) for r in self.runs)
