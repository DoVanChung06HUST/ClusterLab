"""Khung nhập CSV, chọn đặc trưng và chuẩn hóa."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

SCALING_LABELS = {"zscore": "Z-score", "minmax": "Min-Max [0, 1]", "none": "Không chuẩn hóa"}


class DataPanel(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("1. Dữ liệu", parent)
        self.open_button = QPushButton("Mở file CSV...")
        self.file_label = QLabel("Chưa có dữ liệu")
        self.file_label.setWordWrap(True)
        self.feature_list = QListWidget()
        self.feature_list.setMaximumHeight(120)
        self.scaling_combo = QComboBox()
        for key, text in SCALING_LABELS.items():
            self.scaling_combo.addItem(text, key)
        self.prepare_button = QPushButton("Áp dụng tiền xử lý")
        self.prepare_button.setEnabled(False)

        form = QFormLayout()
        form.addRow("Chuẩn hóa:", self.scaling_combo)
        layout = QVBoxLayout(self)
        layout.addWidget(self.open_button)
        layout.addWidget(self.file_label)
        layout.addWidget(QLabel("Đặc trưng số:"))
        layout.addWidget(self.feature_list)
        layout.addLayout(form)
        layout.addWidget(self.prepare_button)

    def set_columns(self, columns: list[str], unchecked: tuple = ()) -> None:
        self.feature_list.clear()
        for col in columns:
            item = QListWidgetItem(col)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked if col in unchecked else Qt.Checked)
            self.feature_list.addItem(item)
        self.prepare_button.setEnabled(bool(columns))

    def selected_features(self) -> list[str]:
        return [
            self.feature_list.item(i).text()
            for i in range(self.feature_list.count())
            if self.feature_list.item(i).checkState() == Qt.Checked
        ]

    def scaling(self) -> str:
        return self.scaling_combo.currentData()
