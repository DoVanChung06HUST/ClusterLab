"""ResultExporter: kiểm tra yêu cầu xuất và giao cho ResultWriter phù hợp (UC06, BR08)."""

from __future__ import annotations

from typing import Mapping, Optional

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
