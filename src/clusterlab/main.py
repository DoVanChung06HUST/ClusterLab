"""Điểm bắt đầu chương trình: lắp các lớp thực thi rồi mở cửa sổ chính.

Chạy:  python -m clusterlab.main
"""

import sys


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from clusterlab.business.controllers import DataController, create_clustering_controller
    from clusterlab.business.preprocessing import DataPreprocessor
    from clusterlab.data_access.readers.csv_reader import CSVReader
    from clusterlab.presentation.main_window import MainWindow
    from clusterlab.presentation.style import STYLESHEET

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    window = MainWindow(
        data_controller=DataController(CSVReader(), DataPreprocessor()),
        clustering_controller=create_clustering_controller(),
    )
    window.show()
    if len(sys.argv) > 1:  # cho phép mở sẵn file: python -m clusterlab.main datasets/ba_cum.csv
        window.load_csv(sys.argv[1])
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
