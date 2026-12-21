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

    COLUMNS = ("run_id", "value", "k", "init_method", "seed", "n_init",
               "wcss", "silhouette", "n_iter", "stop_reason")

    def to_rows(self) -> list[tuple]:
        """Bảng so sánh: mỗi lần chạy một dòng theo thứ tự COLUMNS.

        Silhouette không xác định được ghi là None.
        """
        rows = []
        for value, run, ev in zip(self.values, self.runs, self.evaluations):
            cfg = run.config
            rows.append((run.run_id, value, cfg.k, cfg.init_method, cfg.seed, cfg.n_init,
                         ev.wcss, ev.silhouette, run.n_iter, run.stop_reason.value))
        return rows
