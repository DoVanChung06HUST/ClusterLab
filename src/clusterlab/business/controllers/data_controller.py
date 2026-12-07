"""DataController: điểm vào của tầng giao diện cho UC01–UC06.

Điều phối nhập dữ liệu (Factory Method), chỉnh sửa (Command), làm sạch,
chọn đặc trưng, chuẩn hóa và xuất kết quả. Không phụ thuộc PySide6.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from clusterlab.business.preprocessing import DataPreprocessor
from clusterlab.business.preprocessing.commands import (
    AddRowCommand,
    Command,
    CommandHistory,
    DeleteRowCommand,
    UpdateCellCommand,
)
from clusterlab.data_access.exporters import ResultExporter
from clusterlab.data_access.readers import ImporterRegistry, default_importer_registry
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
        importers: ImporterRegistry,
        preprocessor: DataPreprocessor,
        history: CommandHistory,
        exporter: ResultExporter,
    ) -> None:
        self._importers = importers
        self._preprocessor = preprocessor
        self._history = history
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
        return self._importers.extensions

    def add_change_listener(self, listener: ChangeListener) -> None:
        """Đăng ký nhận thông báo khi dữ liệu đổi (dùng để vô hiệu kết quả cũ, BR08)."""
        self._listeners.append(listener)

    def is_stale(self, prepared: PreparedDataset) -> bool:
        ds = self._dataset
        return ds is None or prepared.source_name != ds.name or prepared.source_version != ds.version

    # ---------- UC01: nhập dữ liệu ----------

    def import_data(self, path) -> Dataset:
        importer = self._importers.importer_for(path)
        dataset = importer.import_dataset(Path(path))
        self._dataset = dataset
        self._history.clear()
        numeric = dataset.numeric_feature_names
        self._selection = FeatureSelection(numeric) if numeric else None
        self._notify()
        return dataset

    # ---------- UC02: chỉnh sửa, Undo/Redo ----------

    def edit_data(self, command: Command) -> None:
        self._require_dataset()
        self._history.execute(command)
        self._notify()

    def add_row(self, values: Sequence[Any]) -> int:
        command = AddRowCommand(self._require_dataset(), values)
        self.edit_data(command)
        return command.row_id

    def update_cell(self, row_id: int, column: str, value: Any) -> None:
        self.edit_data(UpdateCellCommand(self._require_dataset(), row_id, column, value))

    def delete_row(self, row_id: int) -> None:
        self.edit_data(DeleteRowCommand(self._require_dataset(), row_id))

    def undo(self) -> str:
        command = self._history.undo()
        self._notify()
        return command.description

    def redo(self) -> str:
        command = self._history.redo()
        self._notify()
        return command.description

    # ---------- UC03, UC04, UC05 ----------

    def select_features(self, feature_names: Sequence[str]) -> FeatureSelection:
        self._selection = self._preprocessor.select_features(self._require_dataset(), feature_names)
        return self._selection

    def clean_data(self, options: CleaningOptions) -> CleaningReport:
        """Lưu tùy chọn làm sạch và trả báo cáo xem trước, chưa chuẩn hóa."""
        report = self._preprocessor.preview_cleaning(self._require_dataset(), self._require_selection(), options)
        self._cleaning = options
        return report

    def normalize(self, options: ScalingOptions) -> tuple[PreparedDataset, CleaningReport]:
        return self._preprocessor.prepare(
            self._require_dataset(), self._require_selection(), self._cleaning, options
        )

    # ---------- UC06: lưu và xuất ----------

    def export_result(
        self,
        result: ClusteringResult,
        path,
        export_format: str = "csv",
        evaluation: Optional[EvaluationResult] = None,
    ) -> Path:
        request = ExportRequest(run_id=result.run_id, path=Path(path), export_format=export_format)
        return self._exporter.export(request, result, evaluation)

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


def create_data_controller() -> DataController:
    return DataController(
        importers=default_importer_registry(),
        preprocessor=DataPreprocessor(),
        history=CommandHistory(),
        exporter=ResultExporter(),
    )
