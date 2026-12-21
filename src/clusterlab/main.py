"""Điểm bắt đầu chương trình: đọc cấu hình, lắp các lớp thực thi và mở cửa sổ chính.

Chạy:  python -m clusterlab.main [file_dữ_liệu]
"""

import logging
import sys


def main() -> int:
    from PySide6.QtWidgets import QApplication, QMessageBox

    from clusterlab.data_access.repositories import InMemoryResultRepository
    from clusterlab.business.controllers import create_clustering_controller, create_data_controller
    from clusterlab.data_access.config_loader import load_app_config
    from clusterlab.presentation.main_window import MainWindow
    from clusterlab.presentation.style import STYLESHEET
    from clusterlab.shared.exceptions import ConfigFileError
    from clusterlab.shared.models import AppConfig
    from clusterlab.shared.paths import resource_path

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    try:
        config = load_app_config()
    except ConfigFileError as exc:
        QMessageBox.warning(None, "ClusterLab", f"{exc}\nDùng cấu hình mặc định.")
        config = AppConfig()

    samples = resource_path(config.sample_data_dir)
    logging.getLogger("clusterlab").info("Thư mục dữ liệu mẫu: %s (tồn tại: %s)", samples, samples.is_dir())

    repository = InMemoryResultRepository()
    data_controller = create_data_controller(repository)
    clustering_controller = create_clustering_controller(repository, config.silhouette_sample_size)
    # Ghép nối hai phân hệ: dữ liệu gốc đổi thì kết quả phân cụm hiện tại hết hiệu lực (BR08)
    data_controller.add_change_listener(lambda _ds: clustering_controller.invalidate())

    window = MainWindow(data_controller, clustering_controller, config)
    window.show()
    if len(sys.argv) > 1:
        window.load_file(sys.argv[1])
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
