from collections.abc import Callable

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from ..core.generator import Password, Phrase, Pin, Result, check


def row(*items: QWidget) -> QWidget:
    w = QWidget()
    layout = QHBoxLayout(w)
    layout.setContentsMargins(0, 0, 0, 0)
    for item in items:
        layout.addWidget(item)
    return w


def spin(name: str, low: int, high: int, value: int) -> QSpinBox:
    s = QSpinBox()
    s.setRange(low, high)
    s.setValue(value)
    s.setAccessibleName(name)
    return s


def button(text: str, slot: Callable, tip: str = "") -> QPushButton:
    b = QPushButton(text)
    b.clicked.connect(slot)
    b.setToolTip(tip or text)
    return b


def field(name: str, secret: bool = False) -> QLineEdit:
    f = QLineEdit()
    f.setMaxLength(256)
    f.setAccessibleName(name)
    f.setPlaceholderText(name)
    if secret:
        f.setEchoMode(QLineEdit.EchoMode.Password)
    return f


def options(*labels: str) -> list[QCheckBox]:
    return [QCheckBox(label) for label in labels]


class Worker(QThread):
    ready = Signal(object)
    progress = Signal(int, int)
    failed = Signal(str)

    def __init__(self, recipe: Password | Pin | Phrase, count: int):
        super().__init__()
        self.recipe = recipe
        self.count = count

    def run(self) -> None:
        try:
            check(self.count, 1, 1000)
            results = []
            for i in range(1, self.count + 1):
                if self.isInterruptionRequested():
                    return
                results.append(self.recipe.generate())
                if self.count > 1 and i % max(1, self.count // 50) == 0:
                    self.progress.emit(i, self.count)
            self.ready.emit(results)
        except ValueError as exc:
            self.failed.emit(str(exc))
        except Exception:
            self.failed.emit("No se pudo completar la generación.")


class Table(QTableWidget):
    def __init__(self) -> None:
        super().__init__(0, 1)
        self.setHorizontalHeaderLabels(["Selecciona una fila para copiar"])
        self.horizontalHeader().setStretchLastSection(True)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.values: list[Result] = []

    def set_revealed(self, visible: bool) -> None:
        """Cambiar la visibilidad sin alterar la fila seleccionada."""
        for i, result in enumerate(self.values):
            item = self.item(i, 0)
            if item is not None:
                item.setText(result.value if visible else "••••••••")

    def fill(self, values: list[Result], visible: bool = False) -> None:
        self.values = values
        self.setRowCount(len(values))
        for i, result in enumerate(values):
            self.setItem(
                i, 0, QTableWidgetItem(result.value if visible else "••••••••")
            )
        if values:
            self.setCurrentCell(0, 0)
