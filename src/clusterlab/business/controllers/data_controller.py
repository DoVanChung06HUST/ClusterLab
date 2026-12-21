"""DataController: điểm vào của tầng giao diện cho UC01–UC06.

Điều phối nhập dữ liệu (Factory Method), chỉnh sửa (EditCommand), làm sạch,
chọn đặc trưng, chuẩn hóa và xuất kết quả. Không phụ thuộc PySide6.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from clusterlab.business.preprocessing import DataPreprocessor
from clusterlab.business.preprocessing.commands import (
    AddRowCommand,
    EditCommand,
    CommandHistory,
    DeleteRowCommand,
    UpdateRowCommand,
)
from clusterlab.data_access.exporters import ResultExporter
from clusterlab.data_access.readers import ReaderCreatorRegistry, default_reader_creator_registry
from clusterlab.data_access.repositories import InMemoryResultRepository
from clusterlab.shared.interfaces import ResultRepository
from clusterlab.shared.exceptions import ControllerStateError
from clusterlab.shared.models import (
    CleaningOptions,
    CleaningReport,
    ClusteringResult,
    Dataset,
    EvaluationResult,
    ExportRequest,
    FeatureSelection,
    PreparedDataset,
    ScalingOptions,
)

ChangeListener = Callable[[Dataset], None]


class DataController:
    def __init__(
        self,
        creators: ReaderCreatorRegistry,
        preprocessor: DataPreprocessor,
        history: CommandHistory,
        exporter: ResultExporter,
        repository: ResultRepository,
    ) -> None:
        self._creators = creators
        self._preprocessor = preprocessor
        self._history = history
        self._repository = repository
        self._exporter = exporter
        self._dataset: Optional[Dataset] = None
        self._selection: Optional[FeatureSelection] = None
        self._cleaning = CleaningOptions()
        self._listeners: list[ChangeListener] = []

    # ---------- trạng thái ----------

    @property
    def dataset(self) -> Optional[Dataset]:
        return self._dataset

    @property
    def selection(self) -> Optional[FeatureSelection]:
        return self._selection

    @property
    def cleaning_options(self) -> CleaningOptions:
        return self._cleaning

    @property
    def history(self) -> CommandHistory:
        return self._history

    @property
    def supported_extensions(self) -> tuple:
        return self._creators.extensions

    def add_change_listener(self, listener: ChangeListener) -> None:
        """Đăng ký nhận thông báo khi dữ liệu đổi (dùng để vô hiệu kết quả cũ, BR08)."""
        self._listeners.append(listener)

    def is_stale(self, prepared: PreparedDataset) -> bool:
        ds = self._dataset
        return ds is None or prepared.source_name != ds.name or prepared.source_version != ds.version

    # ---------- UC01: nhập dữ liệu ----------

    def import_data(self, path) -> Dataset:
        creator = self._creators.creator_for(path)
        dataset = creator.load(Path(path))
        self._dataset = dataset
        self._history.clear()
        numeric = dataset.numeric_feature_names
        self._selection = FeatureSelection(numeric) if numeric else None
        self._notify()
        return dataset

    # ---------- UC02: chỉnh sửa, Undo/Redo ----------

    def edit_data(self, command: EditCommand) -> None:
        self._history.execute(command, self._require_dataset())
        self._notify()

    def add_row(self, values: Sequence[Any]) -> int:
        command = AddRowCommand(values)
        self.edit_data(command)
        return command.row_id

    def update_cell(self, row_id: int, column: str, value: Any) -> None:
        dataset = self._require_dataset()
        values = list(dataset.get_row(row_id).values)
        values[dataset.column_index(column)] = value
        self.edit_data(UpdateRowCommand(row_id, values))

    def delete_row(self, row_id: int) -> None:
        self.edit_data(DeleteRowCommand(row_id))

    def undo(self) -> str:
        command = self._history.undo(self._require_dataset())
        self._notify()
        return command.description

    def redo(self) -> str:
        command = self._history.redo(self._require_dataset())
        self._notify()
        return command.description

    # ---------- UC03, UC04, UC05 ----------

    def select_features(self, selection: FeatureSelection | Sequence[str]) -> FeatureSelection:
        self._selection = self._preprocessor.select(self._require_dataset(), selection)
        return self._selection

    def clean_data(self, options: CleaningOptions) -> CleaningReport:
        """Lưu tùy chọn làm sạch và trả báo cáo xem trước, chưa chuẩn hóa."""
        report = self._preprocessor.clean(self._require_dataset(), options, self._require_selection()).report
        self._cleaning = options
        return report

    def normalize(self, options: ScalingOptions) -> tuple[PreparedDataset, CleaningReport]:
        return self._preprocessor.prepare(
            self._require_dataset(), self._require_selection(), self._cleaning, options
        )

    # ---------- UC06: lưu và xuất ----------

    def save_result(self, result: ClusteringResult) -> None:
        self._repository.save(result)

    def export_result(
        self,
        request: ExportRequest,
        evaluation: Optional[EvaluationResult] = None,
    ) -> Path:
        result = self._repository.get(request.run_id)
        return self._exporter.export(request, result, evaluation)

    def export_table(self, path, columns, rows) -> Path:
        """Xuất bảng Elbow hoặc bảng so sánh thực nghiệm ra CSV."""
        return self._exporter.export_table(path, columns, rows)

    # ---------- nội bộ ----------

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener(self._dataset)

    def _require_dataset(self) -> Dataset:
        if self._dataset is None:
            raise ControllerStateError("Chưa nhập dữ liệu")
        return self._dataset

    def _require_selection(self) -> FeatureSelection:
        if self._selection is None:
            raise ControllerStateError("Chưa chọn đặc trưng")
        return self._selection


def create_data_controller(repository: Optional[ResultRepository] = None) -> DataController:
    return DataController(
        creators=default_reader_creator_registry(),
        preprocessor=DataPreprocessor(),
        history=CommandHistory(),
        exporter=ResultExporter(),
        repository=repository if repository is not None else InMemoryResultRepository(),
    )
