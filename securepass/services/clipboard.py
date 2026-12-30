from PySide6.QtCore import QMimeData, QTimer
from PySide6.QtWidgets import QApplication


class Clipboard:
    def __init__(self) -> None:
        self.board = QApplication.clipboard()
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.clear)
        self.value = ""
        self.source: QMimeData | None = None
        self.board.dataChanged.connect(self.changed)

    def changed(self) -> None:
        # Qt puede notificar varias veces la misma copia. Otra copia, incluso
        # con texto idéntico, tiene un objeto de datos distinto.
        if self.source is not None and self.board.mimeData() is not self.source:
            self.forget()

    def forget(self) -> None:
        self.timer.stop()
        self.value = ""
        self.source = None

    def copy(self, value: str, seconds: int) -> bool:
        self.forget()
        data = QMimeData()
        data.setText(value)
        # Petición de exclusión del historial para gestores compatibles.
        data.setData("application/x-copyq-secret", b"1")
        data.setData("x-kde-passwordManagerHint", b"secret")
        data.setData("application/x-kde-passwordManagerHint", b"secret")
        self.board.setMimeData(data)
        source = self.board.mimeData()
        if source is None or source.text() != value:
            return False
        self.source = source
        self.value = value
        if seconds:
            self.timer.start(seconds * 1000)
        return True

    def clear(self) -> bool:
        """Indicar si el escritorio debe procesar una sustitución antes de salir."""
        replaced = False
        if (
            self.source is not None
            and self.board.mimeData() is self.source
            and self.board.text() == self.value
        ):
            # Liberar la selección puede restaurar la copia en otros procesos.
            if QApplication.platformName() in ("xcb", "wayland", "wayland-egl"):
                self.board.setText("")
                replaced = True
            else:
                self.board.clear()
        self.forget()
        return replaced
