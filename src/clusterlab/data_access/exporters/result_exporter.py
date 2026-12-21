"""ResultExporter: kiểm tra yêu cầu xuất và giao cho ResultWriter phù hợp (UC06, BR08)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence

from clusterlab.data_access.exporters.result_writers import CSVResultWriter, JSONResultWriter, ResultWriter
from clusterlab.shared.exceptions import ExportError
from clusterlab.shared.models import ClusteringResult, EvaluationResult, ExportFormat, ExportRequest


class ResultExporter:
    def __init__(self, writers: Optional[Mapping[ExportFormat, ResultWriter]] = None) -> None:
        if writers is None:
            writers = {w.export_format: w for w in (CSVResultWriter(), JSONResultWriter())}
        self._writers = dict(writers)

    def export(
        self,
        request: ExportRequest,
        result: ClusteringResult,
        evaluation: Optional[EvaluationResult] = None,
    ):
        if request.run_id != result.run_id:
            raise ExportError("Yêu cầu xuất không khớp lần chạy")
        if evaluation is not None and evaluation.run_id != result.run_id:
            raise ExportError("Kết quả đánh giá không thuộc lần chạy cần xuất")
        writer = self._writers.get(request.export_format)
        if writer is None:
            raise ExportError(f"Không hỗ trợ xuất {request.export_format.value}")
        path = request.path
        if path.suffix.lower() != f".{request.export_format.value}":
            path = path.with_name(path.name + f".{request.export_format.value}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            writer.write(path, result, evaluation)
        except OSError as exc:
            raise ExportError(f"Không ghi được file {path}: {exc}") from exc
        return path

    def export_table(self, path, columns: Sequence[str], rows: Iterable[Sequence]) -> Path:
        """Ghi một bảng số liệu (Elbow, so sánh thực nghiệm) ra CSV.

        Số thực ghi 6 chữ số có nghĩa, None ghi "N/A", giá trị đúng/sai ghi 1/0.
        """
        path = Path(path)
        if path.suffix.lower() != ".csv":
            path = path.with_name(path.name + ".csv")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(list(columns))
                for row in rows:
                    writer.writerow([_format_cell(v) for v in row])
        except OSError as exc:
            raise ExportError(f"Không ghi được file {path}: {exc}") from exc
        return path


def _format_cell(value):
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, float):
        return f"{value:.6g}"
    return value
