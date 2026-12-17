"""Bảng màu navy và stylesheet cho GUI, đồng bộ với tông slide.

Matplotlib cũng dùng chung bảng màu này (xem apply_matplotlib_style) để biểu
đồ và khung giao diện nhìn như một khối.
"""

NAVY = "#1f3b73"
NAVY_DARK = "#14284f"
NAVY_SOFT = "#e8edf7"
ACCENT = "#3d7bd9"
BG = "#f3f5f9"
CARD = "#ffffff"
BORDER = "#dde3ee"
TEXT = "#1c2333"
MUTED = "#5b6782"

# Màu cụm: dễ phân biệt, không quá chói, hợp với nền trắng và tông navy
CLUSTER_COLORS = (
    "#3d7bd9", "#f28e2b", "#2ca58d", "#e15759", "#8e6bbf",
    "#b07a4f", "#e377c2", "#7f8c8d", "#bcbd22", "#17becf",
)

FONT_FAMILY = '"Segoe UI", "Inter", "Noto Sans", "DejaVu Sans", sans-serif'

STYLESHEET = f"""
* {{ font-family: {FONT_FAMILY}; }}
QWidget {{ color: {TEXT}; font-size: 10pt; }}
QMainWindow, QWidget#Central, QWidget#Sidebar, QScrollArea, QScrollArea > QWidget > QWidget#Sidebar {{
    background: {BG};
}}
QLabel, QCheckBox {{ background: transparent; }}
QToolTip {{ background: {NAVY_DARK}; color: white; border: none; padding: 4px 6px; }}

/* Thanh tiêu đề */
QFrame#HeaderBar {{ background: {NAVY}; border: none; }}
QFrame#HeaderBar QLabel {{ background: transparent; color: white; }}
QLabel#AppTitle {{ font-size: 15pt; font-weight: 700; }}
QLabel#AppSubtitle {{ color: #c9d5ee; font-size: 9.5pt; }}

/* Thẻ ở cột trái */
QGroupBox {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 10px;
    margin-top: 22px; padding: 14px 12px 12px 12px; font-weight: 600; color: {NAVY};
    font-size: 10.5pt;
}}
QGroupBox::title {{
    subcontrol-origin: margin; subcontrol-position: top left; left: 4px; top: 2px; padding: 0 4px;
}}
QGroupBox QWidget {{ font-weight: normal; color: {TEXT}; font-size: 10pt; }}
QLabel#Hint {{ color: {MUTED}; font-size: 9pt; }}
QLabel#FileLabel {{ color: {NAVY}; font-weight: 600; }}

/* Nút: chính (navy đặc) và phụ (viền) */
QPushButton, QGroupBox QPushButton, QTabWidget QPushButton, QMessageBox QPushButton {{
    background: {NAVY}; color: white; border: none; border-radius: 6px;
    padding: 7px 14px; font-weight: 600; min-height: 18px;
}}
QPushButton:hover, QGroupBox QPushButton:hover, QTabWidget QPushButton:hover {{ background: {ACCENT}; }}
QPushButton:pressed, QGroupBox QPushButton:pressed {{ background: {NAVY_DARK}; }}
QPushButton:disabled, QGroupBox QPushButton:disabled, QTabWidget QPushButton:disabled {{
    background: #b4bdd0; color: #eef1f6;
}}
QPushButton[secondary="true"], QGroupBox QPushButton[secondary="true"],
QTabWidget QPushButton[secondary="true"] {{
    background: {CARD}; color: {NAVY}; border: 1px solid #b9c4da;
}}
QPushButton[secondary="true"]:hover, QGroupBox QPushButton[secondary="true"]:hover,
QTabWidget QPushButton[secondary="true"]:hover {{ background: {NAVY_SOFT}; border-color: {ACCENT}; }}
QPushButton[secondary="true"]:disabled, QGroupBox QPushButton[secondary="true"]:disabled,
QTabWidget QPushButton[secondary="true"]:disabled {{ color: #a7b0c3; border-color: {BORDER}; background: {CARD}; }}

/* Ô nhập */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {CARD}; border: 1px solid #c9d1e0; border-radius: 6px;
    padding: 4px 8px; min-height: 20px; selection-background-color: {ACCENT};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border: 1px solid {ACCENT}; }}
QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{
    background: #f1f3f7; color: #9aa3b5;
}}
QComboBox QAbstractItemView {{
    background: {CARD}; border: 1px solid {BORDER}; selection-background-color: {NAVY_SOFT};
    selection-color: {NAVY}; outline: none;
}}
QListWidget {{
    background: {CARD}; border: 1px solid #c9d1e0; border-radius: 6px; padding: 4px;
}}
QListWidget::item {{ padding: 3px 2px; }}
QListWidget::item:selected {{ background: {NAVY_SOFT}; color: {NAVY}; }}
QCheckBox {{ spacing: 7px; }}
QCheckBox::indicator {{
    width: 15px; height: 15px; border: 1px solid #9aa6bd; border-radius: 4px; background: {CARD};
}}
QCheckBox::indicator:hover {{ border-color: {ACCENT}; }}
QCheckBox::indicator:checked {{ background: {NAVY}; border-color: {NAVY}; }}
QCheckBox::indicator:disabled {{ background: #eef1f6; border-color: {BORDER}; }}

/* Tab */
QTabWidget::pane {{ border: 1px solid {BORDER}; background: {CARD}; border-radius: 10px; top: -1px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{
    background: transparent; color: {MUTED}; padding: 9px 20px; margin-right: 4px;
    border: none; border-bottom: 3px solid transparent; font-weight: 600;
}}
QTabBar::tab:hover {{ color: {NAVY}; }}
QTabBar::tab:selected {{ color: {NAVY}; border-bottom: 3px solid {NAVY}; }}

/* Bảng */
QTableWidget, QTableView {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px;
    gridline-color: #edf0f6; alternate-background-color: #f6f8fc;
    selection-background-color: {NAVY_SOFT}; selection-color: {NAVY};
}}
QHeaderView {{ background: {CARD}; }}
QHeaderView::section {{
    background: {NAVY_SOFT}; color: {NAVY}; padding: 6px 8px; border: none;
    border-bottom: 1px solid #c9d3e6; font-weight: 700;
}}
QHeaderView::section:vertical {{
    background: {CARD}; color: {MUTED}; font-weight: normal; border-bottom: none;
    border-right: 1px solid #edf0f6; padding: 2px 6px;
}}
QTableCornerButton::section {{ background: {NAVY_SOFT}; border: none; }}

/* Thẻ chỉ số nhanh */
QFrame#StatCard {{ background: {NAVY_SOFT}; border-radius: 8px; }}
QFrame#StatCard QLabel {{ background: transparent; }}
QLabel#StatTitle {{ color: {MUTED}; font-size: 8.5pt; font-weight: 600; }}
QLabel#StatValue {{ color: {NAVY}; font-size: 13pt; font-weight: 700; }}

/* Thanh trạng thái, thanh trượt, thanh cuộn */
QStatusBar {{ background: {NAVY_DARK}; color: white; padding-left: 6px; }}
QStatusBar QLabel {{ background: {NAVY_DARK}; color: white; }}
QSlider::groove:horizontal {{ height: 6px; background: {BORDER}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 3px; }}
QSlider::handle:horizontal {{
    background: {NAVY}; width: 16px; margin: -6px 0; border-radius: 8px; border: 2px solid white;
}}
QScrollArea {{ border: none; background: {BG}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #c3cbdb; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: #9fabc4; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #c3cbdb; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QSplitter::handle {{ background: {CARD}; height: 8px; }}
"""


def apply_matplotlib_style() -> None:
    """Đặt rcParams cho mọi biểu đồ: font gọn, nền trắng, lưới nhạt, bỏ khung trên/phải."""
    import matplotlib
    from cycler import cycler
    from matplotlib import font_manager

    # Chỉ đưa vào font có trên máy để Matplotlib không cảnh báo khi tìm font
    available = {f.name for f in font_manager.fontManager.ttflist}
    families = [f for f in ("Segoe UI", "Inter", "Noto Sans") if f in available] + ["DejaVu Sans"]

    matplotlib.rcParams.update({
        "font.family": families,
        "font.size": 9.5,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.titlecolor": NAVY,
        "axes.titlepad": 10,
        "axes.labelsize": 10,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": "#c3cbdb",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.prop_cycle": cycler(color=list(CLUSTER_COLORS)),
        "grid.color": "#e6eaf2",
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "legend.frameon": True,
        "legend.framealpha": 0.92,
        "legend.edgecolor": BORDER,
        "figure.facecolor": CARD,
        "axes.facecolor": CARD,
        "savefig.facecolor": CARD,
    })
