from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication


def apply(theme: str) -> None:
    scheme = {"Claro": Qt.ColorScheme.Light, "Oscuro": Qt.ColorScheme.Dark}.get(
        theme, Qt.ColorScheme.Unknown
    )
    QApplication.styleHints().setColorScheme(scheme)


def style(theme: str) -> str:
    dark = theme == "Oscuro" or (
        theme == "Automático"
        and QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
    )
    bg, fg, panel, line, accent = (
        ("#101927", "#e9f1ff", "#1b293e", "#50647f", "#215db9")
        if dark
        else ("#f3f6fb", "#152942", "#ffffff", "#b8c7dc", "#1854b0")
    )
    return f"""
    QWidget {{color:{fg};background:{bg}}}
    QLabel#brand {{font-size:21pt;font-weight:bold}}
    QLineEdit,QSpinBox,QPushButton,QTableWidget,QComboBox,QTabBar::tab {{
      background:{panel};border:1px solid {line};border-radius:7px;padding:7px}}
    QLineEdit#result {{font: bold 15pt monospace;padding:12px}}
    QTabWidget::pane {{border:0;padding:6px}}
    QTabBar::tab {{margin-right:3px}}
    QPushButton#primary,QTabBar::tab:selected {{color:white;background:{accent};font-weight:bold}}
    QPushButton:hover,QPushButton#primary:hover,QTabBar::tab:hover {{background:#3367a8;color:white}}
    QPushButton:pressed,QPushButton#primary:pressed {{background:#153660;color:white}}
    QPushButton:disabled {{color:#828b99}}
    QPushButton:focus,QLineEdit:focus,QSpinBox:focus {{border:2px solid #4587ee}}
    QProgressBar {{background:{line};border:0;border-radius:4px;max-height:8px}}
    QProgressBar::chunk {{background:#11967a;border-radius:4px}}
    QCheckBox {{spacing:7px;padding:3px}}
    QCheckBox::indicator {{width:14px;height:14px;border:1px solid #7990ab;border-radius:4px;background:{panel}}}
    QCheckBox::indicator:checked {{background:#2374da;border:2px solid #91b9ef}}
    """
