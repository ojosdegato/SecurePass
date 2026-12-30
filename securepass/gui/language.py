"""Enlaza los textos estáticos antes de introducir datos de la sesión."""

from collections.abc import Callable
from functools import partial

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QTabWidget,
    QWidget,
)

from ..i18n import translate


class Language:
    def __init__(self, body: QWidget):
        self.qt = QTranslator(body)
        self.qt.load(
            QLocale("es_ES"),
            "qtbase",
            "_",
            QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath),
        )
        self.bindings: list[tuple[Callable[[str], None], str]] = []
        for widget in body.findChildren(QWidget):
            if isinstance(widget, (QLabel, QPushButton, QCheckBox)) and widget.text():
                self.bindings.append((widget.setText, widget.text()))
            if isinstance(widget, QLineEdit) and widget.placeholderText():
                self.bindings.append(
                    (widget.setPlaceholderText, widget.placeholderText())
                )
            if widget.accessibleName():
                self.bindings.append(
                    (widget.setAccessibleName, widget.accessibleName())
                )
            if widget.toolTip():
                self.bindings.append((widget.setToolTip, widget.toolTip()))
            if isinstance(widget, QTabWidget):
                for i in range(widget.count()):
                    self.bindings.append(
                        (partial(widget.setTabText, i), widget.tabText(i))
                    )

    def apply(self, code: str) -> None:
        QApplication.removeTranslator(self.qt)
        if code == "es":
            QApplication.installTranslator(self.qt)
        for setter, source in self.bindings:
            setter(translate(source, code))
