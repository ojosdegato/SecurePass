import sys

from PySide6.QtWidgets import QApplication

from .gui.main_window import Window


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = Window()
    window.show()
    return app.exec()
