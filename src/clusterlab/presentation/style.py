"""Bảng màu navy cho GUI demo, đồng bộ với tông slide."""

NAVY = "#1f3b73"
NAVY_DARK = "#14284f"
ACCENT = "#3d7bd9"
BG = "#f4f6fa"

STYLESHEET = f"""
QMainWindow, QWidget {{ background: {BG}; color: #1c2333; font-size: 10pt; }}
QGroupBox {{
    background: white; border: 1px solid #d5dbe7; border-radius: 6px;
    margin-top: 14px; padding: 10px 8px 8px 8px; font-weight: 600; color: {NAVY};
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}
QGroupBox QWidget {{ background: white; font-weight: normal; color: #1c2333; }}
QGroupBox QPushButton, QPushButton {{
    background: {NAVY}; color: white; border: none; border-radius: 4px;
    padding: 6px 12px; font-weight: 600;
}}
QGroupBox QPushButton:hover, QPushButton:hover {{ background: {ACCENT}; }}
QGroupBox QPushButton:disabled, QPushButton:disabled {{ background: #9aa6bd; }}
QTabWidget::pane {{ border: 1px solid #d5dbe7; background: white; border-radius: 4px; }}
QTabBar::tab {{
    background: #e3e8f2; color: {NAVY}; padding: 7px 18px; margin-right: 2px;
    border-top-left-radius: 4px; border-top-right-radius: 4px;
}}
QTabBar::tab:selected {{ background: {NAVY}; color: white; font-weight: 600; }}
QHeaderView::section {{
    background: {NAVY}; color: white; padding: 4px; border: none; font-weight: 600;
}}
QTableWidget {{ background: white; gridline-color: #e1e6ef; alternate-background-color: #f2f5fb; }}
QStatusBar {{ background: {NAVY_DARK}; color: white; }}
QStatusBar QLabel {{ background: {NAVY_DARK}; color: white; }}
QSlider::groove:horizontal {{ height: 6px; background: #d5dbe7; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {NAVY}; width: 14px; margin: -5px 0; border-radius: 7px; }}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QListWidget {{
    background: white; border: 1px solid #c5cddd; border-radius: 3px; padding: 2px 4px;
}}
"""
