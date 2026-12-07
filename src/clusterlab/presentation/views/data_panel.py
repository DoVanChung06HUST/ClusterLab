"""Khung nhập dữ liệu, chọn đặc trưng, làm sạch và chuẩn hóa (UC01, UC03–UC05)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

SCALING_LABELS = {
    "zscore": "Z-score",
    "minmax": "Min-Max [0, 1]",
    "robust": "Robust (trung vị, IQR)",
    "none": "Không chuẩn hóa",
}
MISSING_LABELS = {"drop": "Bỏ dòng", "mean": "Điền trung bình", "median": "Điền trung vị"}


def _fill_combo(combo: QComboBox, labels: dict, default: str) -> None:
    for key, text in labels.items():
        combo.addItem(text, key)
    index = combo.findData(default)
    combo.setCurrentIndex(max(index, 0))


class DataPanel(QGroupBox):
    def __init__(self, default_scaling: str = "zscore", default_missing: str = "drop", parent=None) -> None:
        super().__init__("1. Dữ liệu", parent)
        self.open_button = QPushButton("Mở file CSV / TSV / JSON...")
        self.file_label = QLabel("Chưa có dữ liệu")
        self.file_label.setObjectName("FileLabel")
        self.file_label.setWordWrap(True)
        self.feature_list = QListWidget()
        self.feature_list.setMaximumHeight(90)
        self.missing_combo = QComboBox()
        _fill_combo(self.missing_combo, MISSING_LABELS, default_missing)
        self.duplicate_check = QCheckBox("Bỏ dòng trùng")
        self.scaling_combo = QComboBox()
        _fill_combo(self.scaling_combo, SCALING_LABELS, default_scaling)
        self.prepare_button = QPushButton("Áp dụng tiền xử lý")
        self.prepare_button.setEnabled(False)
        self.report_label = QLabel("")
        self.report_label.setObjectName("Hint")
        self.report_label.setWordWrap(True)

        form = QFormLayout()
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(9)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.addRow("Giá trị thiếu:", self.missing_combo)
        form.addRow("", self.duplicate_check)
        form.addRow("Chuẩn hóa:", self.scaling_combo)
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addWidget(self.open_button)
        layout.addWidget(self.file_label)
        features_title = QLabel("Đặc trưng số dùng để phân cụm")
        features_title.setObjectName("Hint")
        layout.addWidget(features_title)
        layout.addWidget(self.feature_list)
        layout.addLayout(form)
        layout.addWidget(self.prepare_button)
        layout.addWidget(self.report_label)

    def set_columns(self, columns, checked) -> None:
        self.feature_list.clear()
        for col in columns:
            item = QListWidgetItem(col)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if col in checked else Qt.Unchecked)
            self.feature_list.addItem(item)
        self.prepare_button.setEnabled(bool(columns))

    def selected_features(self) -> list[str]:
        items = (self.feature_list.item(i) for i in range(self.feature_list.count()))
        return [it.text() for it in items if it.checkState() == Qt.Checked]

    def scaling(self) -> str:
        return self.scaling_combo.currentData()

    def missing_strategy(self) -> str:
        return self.missing_combo.currentData()
