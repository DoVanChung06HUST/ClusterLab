"""Ghi một kết quả phân cụm ra file. Mỗi định dạng là một lớp con của ResultWriter."""

from __future__ import annotations

import csv
import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from clusterlab.shared.models import ClusteringResult, EvaluationResult, ExportFormat


class ResultWriter(ABC):
    export_format: ExportFormat

    @abstractmethod
    def write(self, path: Path, result: ClusteringResult, evaluation: Optional[EvaluationResult]) -> None:
        ...


class CSVResultWriter(ResultWriter):
    """Một dòng cho mỗi bản ghi: ID dòng, cụm, giá trị đặc trưng ở thang gốc."""

    export_format = ExportFormat.CSV

    def write(self, path, result, evaluation):
        prepared = result.prepared_dataset
        original = prepared.to_original_scale(prepared.X)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["row_id", "cluster_id", *prepared.feature_names])
            for a, values in zip(result.assignments, original):
                writer.writerow([a.row_id, a.cluster_id, *(f"{v:.6g}" for v in values)])


class JSONResultWriter(ResultWriter):
    """Tóm tắt đầy đủ lần chạy: cấu hình, chỉ số, tâm cụm, lịch sử WCSS, nhãn."""

    export_format = ExportFormat.JSON

    def write(self, path, result, evaluation):
        prepared = result.prepared_dataset
        cfg = result.config
        centroids_original = prepared.to_original_scale(result.centroids)
        data = {
            "run_id": result.run_id,
            "source": {"name": prepared.source_name, "version": prepared.source_version},
            "features": list(prepared.feature_names),
            "scaling": prepared.scaling.method.value if prepared.scaling else "none",
            "config": {
                "k": cfg.k, "init_method": cfg.init_method, "max_iter": cfg.max_iter,
                "tolerance": cfg.tolerance, "seed": cfg.seed, "n_init": cfg.n_init,
            },
            "stop_reason": result.stop_reason.value,
            "converged": result.converged,
            "n_iter": result.n_iter,
            "elapsed_time_s": result.elapsed_time,
            "wcss": result.wcss,
            "trial_wcss": list(result.trial_wcss),
            "silhouette": None if evaluation is None else evaluation.silhouette,
            "silhouette_note": None if evaluation is None else evaluation.reason,
            "clusters": [
                {
                    "cluster_id": c.cluster_id,
                    "size": c.size,
                    "centroid_scaled": c.centroid.coordinates.tolist(),
                    "centroid_original": centroids_original[c.cluster_id - 1].tolist(),
                }
                for c in result.clusters
            ],
            "wcss_history": [s.wcss for s in result.history],
            "assignments": [{"row_id": a.row_id, "cluster_id": a.cluster_id} for a in result.assignments],
        }
        Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=_to_builtin), encoding="utf-8")


def _to_builtin(value):
    # numpy int64/float64 trong row_id -> kiểu Python thường
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"Không ghi được kiểu {type(value).__name__} ra JSON")
