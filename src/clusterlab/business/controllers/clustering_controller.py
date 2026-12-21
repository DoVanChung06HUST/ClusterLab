"""ClusteringController: điểm vào của tầng giao diện cho UC07–UC12.

Controller chỉ điều phối: giữ dữ liệu, cấu hình và các kết quả hiện tại,
còn tính toán giao cho KMeansEngine, ClusterEvaluator, ElbowAnalyzer và
ExperimentRunner. Lớp này không phụ thuộc PySide6.
"""

from __future__ import annotations

from typing import Optional, Sequence

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.evaluation import ClusterEvaluator, ElbowAnalyzer, ExperimentRunner
from clusterlab.shared.exceptions import ControllerStateError
from clusterlab.shared.interfaces import IterationObserver, ResultRepository
from clusterlab.shared.models import (
    ClusteringResult,
    ElbowResult,
    EvaluationResult,
    ExperimentResult,
    IterationSnapshot,
    KMeansConfig,
    PreparedDataset,
)


class ClusteringController:
    def __init__(
        self,
        engine: KMeansEngine,
        evaluator: ClusterEvaluator,
        elbow_analyzer: ElbowAnalyzer,
        experiment_runner: ExperimentRunner,
        repository: ResultRepository,
    ) -> None:
        self._engine = engine
        self._evaluator = evaluator
        self._elbow = elbow_analyzer
        self._experiments = experiment_runner
        self._dataset: Optional[PreparedDataset] = None
        self._config: Optional[KMeansConfig] = None
        self._current: Optional[ClusteringResult] = None
        self._repository = repository

    # ---------- Trạng thái ----------

    @property
    def dataset(self) -> Optional[PreparedDataset]:
        return self._dataset

    @property
    def config(self) -> Optional[KMeansConfig]:
        return self._config

    @property
    def current_result(self) -> Optional[ClusteringResult]:
        return self._current

    def set_dataset(self, dataset: PreparedDataset) -> None:
        """Dữ liệu mới làm kết quả hiện tại hết hiệu lực, lịch sử chạy vẫn giữ (BR08)."""
        self._dataset = dataset
        self._current = None

    def invalidate(self) -> None:
        """Dữ liệu gốc vừa đổi: bỏ dữ liệu đã chuẩn bị và kết quả hiện tại, giữ kho kết quả."""
        self._dataset = None
        self._current = None

    def list_results(self) -> list[ClusteringResult]:
        return self._repository.list_all()

    # ---------- UC07: cấu hình ----------

    def configure(
        self,
        k: int,
        init_method: str = "kmeans++",
        max_iter: int = 300,
        tolerance: float = 1e-4,
        seed: Optional[int] = None,
        n_init: int = 1,
    ) -> KMeansConfig:
        self._config = KMeansConfig(
            k=k, init_method=init_method, max_iter=max_iter, tolerance=tolerance, seed=seed,
            n_init=n_init,
        )
        return self._config

    # ---------- UC08: phân cụm ----------

    def run(self, observer: Optional[IterationObserver] = None) -> ClusteringResult:
        dataset, config = self._require_dataset(), self._require_config()
        if observer is not None:
            self._engine.subscribe(observer)
        try:
            result = self._engine.fit(dataset, config)
        finally:
            if observer is not None:
                self._engine.unsubscribe(observer)
        self._repository.save(result)
        self._current = result
        return result

    # ---------- UC09: mô phỏng hội tụ ----------

    def get_iteration(self, iteration: int) -> IterationSnapshot:
        history = self._require_result().history
        if not 0 <= iteration < len(history):
            raise IndexError(f"Vòng lặp {iteration} nằm ngoài [0, {len(history) - 1}]")
        return history[iteration]

    def iteration_count(self) -> int:
        return len(self._require_result().history)

    # ---------- UC10: Elbow ----------

    def suggest_k(self, k_values: Sequence[int]) -> ElbowResult:
        return self._elbow.analyze(self._require_dataset(), k_values, self._require_config())

    # ---------- UC11: đánh giá ----------

    def evaluate(self, run_id: Optional[str] = None) -> EvaluationResult:
        if run_id is None:
            return self._evaluator.evaluate(self._require_result())
        return self._evaluator.evaluate(self._repository.get(run_id))

    # ---------- UC12: so sánh thực nghiệm ----------

    def compare(self, varied_parameter: str, values: Sequence) -> ExperimentResult:
        experiment = self._experiments.run(
            self._require_dataset(), self._require_config(), varied_parameter, values
        )
        for r in experiment.runs:
            self._repository.save(r)
        return experiment

    # ---------- Kiểm tra điều kiện ----------

    def _require_dataset(self) -> PreparedDataset:
        if self._dataset is None:
            raise ControllerStateError("Chưa có dữ liệu đã tiền xử lý")
        return self._dataset

    def _require_config(self) -> KMeansConfig:
        if self._config is None:
            raise ControllerStateError("Chưa cấu hình K-Means")
        return self._config

    def _require_result(self) -> ClusteringResult:
        if self._current is None:
            raise ControllerStateError("Chưa có kết quả phân cụm hiện tại")
        return self._current


def create_clustering_controller(
    repository: ResultRepository,
    silhouette_sample_size: Optional[int] = None,
) -> ClusteringController:
    """Lắp các thành phần mặc định; engine dùng chung cho Elbow và thực nghiệm.

    Kho lưu kết quả được truyền từ ngoài vào (cài đặt ResultRepository nằm ở data_access).
    silhouette_sample_size: None hoặc 0 thì Silhouette tính trên toàn bộ điểm.
    """
    engine = KMeansEngine()
    evaluator = ClusterEvaluator(sample_size=silhouette_sample_size or None)
    return ClusteringController(
        engine=engine,
        evaluator=evaluator,
        elbow_analyzer=ElbowAnalyzer(engine),
        experiment_runner=ExperimentRunner(engine, evaluator),
        repository=repository,
    )
