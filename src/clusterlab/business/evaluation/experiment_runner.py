"""So sánh thực nghiệm khi thay đổi một tham số (UC12, BR16).

Mọi lần chạy dùng cùng PreparedDataset; chỉ tham số khảo sát thay đổi, các
tham số khác lấy từ base_config.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional, Sequence

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.evaluation.cluster_evaluator import ClusterEvaluator
from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models import ExperimentResult, KMeansConfig, PreparedDataset

VARIABLE_PARAMETERS = ("k", "init_method", "max_iter", "tolerance", "seed", "n_init")
MIN_RUNS = 2


class ExperimentRunner:
    def __init__(
        self,
        engine: Optional[KMeansEngine] = None,
        evaluator: Optional[ClusterEvaluator] = None,
    ) -> None:
        self._engine = engine if engine is not None else KMeansEngine()
        self._evaluator = evaluator if evaluator is not None else ClusterEvaluator()

    def run(
        self,
        dataset: PreparedDataset,
        base_config: KMeansConfig,
        varied_parameter: str,
        values: Sequence,
    ) -> ExperimentResult:
        if varied_parameter not in VARIABLE_PARAMETERS:
            raise InvalidConfigError(f"Không hỗ trợ khảo sát tham số {varied_parameter!r}")
        values = list(dict.fromkeys(values))  # bỏ giá trị trùng, giữ thứ tự
        if len(values) < MIN_RUNS:
            raise InvalidConfigError(f"So sánh cần ít nhất {MIN_RUNS} giá trị khác nhau")
        # Tạo hết cấu hình trước để báo lỗi tham số trước khi chạy lần nào
        configs = [replace(base_config, **{varied_parameter: v}) for v in values]
        runs = tuple(self._engine.fit(dataset, cfg) for cfg in configs)
        evaluations = tuple(self._evaluator.evaluate(r) for r in runs)
        return ExperimentResult(runs=runs, evaluations=evaluations, varied_parameter=varied_parameter)
