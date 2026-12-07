"""Chạy GUI trên dữ liệu mẫu và chụp màn hình (widget.grab), không chỉnh sửa ảnh.

    QT_QPA_PLATFORM=offscreen python scripts/capture_screenshots.py <thư_mục_ảnh>
"""

import sys
from pathlib import Path

from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clusterlab.business.controllers import create_clustering_controller, create_data_controller  # noqa: E402
from clusterlab.data_access.config_loader import load_app_config  # noqa: E402
from clusterlab.presentation.main_window import MainWindow  # noqa: E402
from clusterlab.presentation.style import STYLESHEET  # noqa: E402


def settle(app):
    QThreadPool.globalInstance().waitForDone()
    for _ in range(10):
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
    data, clustering = create_data_controller(), create_clustering_controller()
    data.add_change_listener(lambda _ds: clustering.invalidate())
    win = MainWindow(data, clustering, load_app_config())
    win.resize(1400, 980)
    win.show()
    kp, dp = win.kmeans_panel, win.data_panel

    # 1. Nhập dữ liệu khách hàng; ô thiếu hiện trống
    win.load_file(str(ROOT / "datasets" / "khach_hang.csv"))
    shot(app, win, out, "01_nhap_du_lieu.png")

    # 2. Tiền xử lý: bỏ dòng thiếu, Z-score
    dp.missing_combo.setCurrentIndex(dp.missing_combo.findData("drop"))
    dp.scaling_combo.setCurrentIndex(dp.scaling_combo.findData("zscore"))
    win.on_prepare()
    win.tabs.setCurrentIndex(0)
    shot(app, win, out, "02_tien_xu_ly.png")

    # 3. Elbow K = 1..8, seed = 2
    kp.seed_spin.setValue(2)
    win.on_elbow()
    shot(app, win, out, "03_elbow.png")

    # 4. Phân cụm K = 4, K-Means++, seed = 2
    kp.k_spin.setValue(4)
    kp.init_combo.setCurrentIndex(kp.init_combo.findData("kmeans++"))
    win.on_run()
    settle(app)
    win.x_combo.setCurrentIndex(1)
    win.y_combo.setCurrentIndex(2)
    shot(app, win, out, "04_ket_qua_phan_cum.png")
    win.tabs.setCurrentIndex(3)
    shot(app, win, out, "05_chi_so_tam_cum.png")

    # 5. So sánh ba cách khởi tạo, rồi so sánh seed
    kp.param_combo.setCurrentText("init_method")
    win.on_compare()
    shot(app, win, out, "06_so_sanh_khoi_tao.png")
    kp.param_combo.setCurrentText("seed")
    win.on_compare()
    shot(app, win, out, "07_so_sanh_seed.png")

    # 5b. n_init: khởi tạo ngẫu nhiên seed = 50 kẹt cực tiểu địa phương, n_init = 10 thoát ra
    kp.init_combo.setCurrentIndex(kp.init_combo.findData("random"))
    kp.seed_spin.setValue(50)
    kp.n_init_spin.setValue(1)
    win.on_run()
    settle(app)
    win.x_combo.setCurrentIndex(1)
    win.y_combo.setCurrentIndex(2)
    shot(app, win, out, "07b_random_seed50_n_init_1.png")
    kp.n_init_spin.setValue(10)
    win.on_run()
    settle(app)
    win.x_combo.setCurrentIndex(1)
    win.y_combo.setCurrentIndex(2)
    shot(app, win, out, "07c_random_seed50_n_init_10.png")
    kp.param_combo.setCurrentText("n_init")
    win.on_compare()
    shot(app, win, out, "07d_so_sanh_n_init.png")
    kp.n_init_spin.setValue(1)

    # 6. Chỉnh sửa dữ liệu rồi hoàn tác: kết quả cũ hết hiệu lực (BR08)
    win.tabs.setCurrentIndex(0)
    win.data_view.table.item(0, 2).setText("55")
    settle(app)
    shot(app, win, out, "08_sua_du_lieu.png")
    win.data_view.undo_button.click()
    settle(app)

    # 7. Hội tụ từng vòng: dữ liệu 3 cụm, khởi tạo ngẫu nhiên, seed = 3
    win.load_file(str(ROOT / "datasets" / "ba_cum.csv"))
    dp.scaling_combo.setCurrentIndex(dp.scaling_combo.findData("none"))
    win.on_prepare()
    kp.k_spin.setValue(3)
    kp.init_combo.setCurrentIndex(kp.init_combo.findData("random"))
    kp.seed_spin.setValue(3)
    win.on_run()
    settle(app)
    last = win.iter_slider.maximum()
    for t in sorted({0, 1, last // 2, last}):
        win.iter_slider.setValue(t)
        shot(app, win, out, f"09_hoi_tu_vong_{t}.png")


if __name__ == "__main__":
    main()
