"""Chạy GUI demo trên dữ liệu mẫu và chụp màn hình (widget.grab), không chỉnh sửa ảnh.

Chạy không cần màn hình:
    QT_QPA_PLATFORM=offscreen python scripts/capture_screenshots.py <thư_mục_ảnh>
"""

import sys
from pathlib import Path

from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clusterlab.business.controllers import DataController, create_clustering_controller  # noqa: E402
from clusterlab.business.preprocessing import DataPreprocessor  # noqa: E402
from clusterlab.data_access.readers.csv_reader import CSVReader  # noqa: E402
from clusterlab.presentation.main_window import MainWindow  # noqa: E402
from clusterlab.presentation.style import STYLESHEET  # noqa: E402


def settle(app):
    QThreadPool.globalInstance().waitForDone()
    for _ in range(5):
        app.processEvents()


def shot(app, win, out: Path, name: str):
    settle(app)
    win.grab().save(str(out / name))
    print("đã lưu", name, "|", win.statusBar().currentMessage())


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "docs" / "screenshots")
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    win = MainWindow(DataController(CSVReader(), DataPreprocessor()), create_clustering_controller())
    win.resize(1400, 940)
    win.show()
    kp = win.kmeans_panel

    # 1. Dữ liệu khách hàng (4 nhóm, 3 đặc trưng số)
    win.load_csv(str(ROOT / "datasets" / "khach_hang.csv"))
    win.data_panel.scaling_combo.setCurrentIndex(0)  # Z-score
    win.on_prepare()
    win.tabs.setCurrentIndex(0)
    shot(app, win, out, "01_du_lieu.png")

    # 2. Elbow K = 1..8, seed = 2
    kp.kmin_spin.setValue(1)
    kp.kmax_spin.setValue(8)
    kp.seed_spin.setValue(2)
    win.on_elbow()
    shot(app, win, out, "02_elbow.png")

    # 3. Phân cụm K = 4, K-Means++
    kp.k_spin.setValue(4)
    win.on_run()
    settle(app)
    win.x_combo.setCurrentIndex(1)  # thu_nhap
    win.y_combo.setCurrentIndex(2)  # diem_chi_tieu
    win.iter_slider.setValue(win.iter_slider.maximum())
    shot(app, win, out, "03_ket_qua_phan_cum.png")

    # 4. So sánh Random và K-Means++ (seed = 2)
    kp.param_combo.setCurrentText("init_method")
    win.on_compare()
    shot(app, win, out, "04_so_sanh_khoi_tao.png")
    # Cùng K = 4, chỉ đổi seed: thấy được ảnh hưởng của cực tiểu địa phương
    kp.param_combo.setCurrentText("seed")
    kp.values_edit.setText("0, 1, 2, 3, 4")
    win.on_compare()
    shot(app, win, out, "05_so_sanh_seed.png")

    # 5. Hội tụ từng vòng: dữ liệu 3 cụm, khởi tạo ngẫu nhiên
    win.load_csv(str(ROOT / "datasets" / "ba_cum.csv"))
    win.data_panel.scaling_combo.setCurrentIndex(2)  # không chuẩn hóa
    win.on_prepare()
    kp.k_spin.setValue(3)
    kp.init_combo.setCurrentIndex(1)  # random
    kp.seed_spin.setValue(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    win.on_run()
    settle(app)
    last = win.iter_slider.maximum()
    for t in sorted({0, 1, last // 2, last}):
        win.iter_slider.setValue(t)
        shot(app, win, out, f"06_hoi_tu_vong_{t}.png")


if __name__ == "__main__":
    main()
