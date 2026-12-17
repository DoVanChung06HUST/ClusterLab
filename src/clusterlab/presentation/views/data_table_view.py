"""Bảng dữ liệu có thể chỉnh sửa, kèm thanh công cụ Thêm/Xóa/Hoàn tác/Làm lại (UC02).

View chỉ phát signal; việc sửa Dataset do DataController thực hiện qua EditCommand.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class DataTableView(QWidget):
    cell_edited = Signal(int, str, str)  # row_id, tên cột, giá trị mới
    add_requested = Signal()
    delete_requested = Signal(int)  # row_id
    undo_requested = Signal()
    redo_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.add_button = QPushButton("Thêm dòng")
        self.delete_button = QPushButton("Xóa dòng đang chọn")
        self.undo_button = QPushButton("Hoàn tác")
        self.redo_button = QPushButton("Làm lại")
        self.info_label = QLabel("")
        self.info_label.setObjectName("Hint")
        for b in (self.delete_button, self.undo_button, self.redo_button):
            b.setProperty("secondary", True)
        self.table.verticalHeader().setDefaultSectionSize(28)
        self._columns: list[str] = []

        bar = QHBoxLayout()
        for b in (self.add_button, self.delete_button, self.undo_button, self.redo_button):
            bar.addWidget(b)
        bar.addStretch()
        bar.addWidget(self.info_label)
        bar.setSpacing(8)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)
        layout.addLayout(bar)
        layout.addWidget(self.table)

        self.table.itemChanged.connect(self._on_item_changed)
        self.add_button.clicked.connect(self.add_requested)
        self.delete_button.clicked.connect(self._on_delete)
        self.undo_button.clicked.connect(self.undo_requested)
        self.redo_button.clicked.connect(self.redo_requested)
        self.set_history_state(False, False, None, None)
        self.set_editable(False)

    def show_dataset(self, dataset, limit: int) -> None:
        rows = dataset.rows[:limit]
        self._columns = list(dataset.feature_names)
        self.table.blockSignals(True)
        self.table.clear()
        self.table.setRowCount(len(rows))
        self.table.setColumnCount(len(self._columns))
        self.table.setHorizontalHeaderLabels(self._columns)
        self.table.setVerticalHeaderLabels([str(r.row_id) for r in rows])
        for i, row in enumerate(rows):
            for j, value in enumerate(row.values):
                item = QTableWidgetItem(_format(value))
                item.setData(Qt.UserRole, row.row_id)
                if isinstance(value, str) and dataset.features[j].is_numeric:
                    item.setBackground(QColor("#fde8c8"))  # ô không hợp lệ trong cột số
                self.table.setItem(i, j, item)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.blockSignals(False)
        shown = f"hiển thị {len(rows)}/{dataset.n_rows} dòng" if dataset.n_rows > limit else f"{dataset.n_rows} dòng"
        self.info_label.setText(shown)
        self.set_editable(True)

    def set_editable(self, enabled: bool) -> None:
        self.add_button.setEnabled(enabled)
        self.delete_button.setEnabled(enabled)
        self.table.setEditTriggers(
            QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed
            if enabled else QAbstractItemView.NoEditTriggers
        )

    def set_history_state(self, can_undo: bool, can_redo: bool, undo_text, redo_text) -> None:
        self.undo_button.setEnabled(can_undo)
        self.redo_button.setEnabled(can_redo)
        self.undo_button.setToolTip(f"Hoàn tác: {undo_text}" if undo_text else "")
        self.redo_button.setToolTip(f"Làm lại: {redo_text}" if redo_text else "")

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        row_id, column, text = int(item.data(Qt.UserRole)), self._columns[item.column()], item.text()
        # Hoãn tới vòng sự kiện sau: controller sẽ dựng lại bảng, không nên làm khi Qt đang phát itemChanged
        QTimer.singleShot(0, lambda: self.cell_edited.emit(row_id, column, text))

    def _on_delete(self) -> None:
        items = self.table.selectedItems()
        if items:
            self.delete_requested.emit(int(items[0].data(Qt.UserRole)))


def _format(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)
