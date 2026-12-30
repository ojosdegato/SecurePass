from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QPropertyAnimation, QSize, Qt, QTimer
from PySide6.QtGui import QCloseEvent, QIcon, QKeyEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .. import __version__
from ..core.analyzer import analyze
from ..core.generator import GROUPS, Password, Phrase, Pin, Result
from ..i18n import translate
from ..services.clipboard import Clipboard
from ..services.export import export
from ..services.settings import Preferences
from . import themes
from .language import Language
from .widgets import Table, Worker, button, field, options, row, spin


class Window(QScrollArea):
    def __init__(self) -> None:
        super().__init__()
        self.prefs = Preferences()
        self.clip = Clipboard()
        self.worker: Worker | None = None
        self.cancelled = False
        self.closing = False
        self.close_timer = QTimer(self)
        self.close_timer.setSingleShot(True)
        self.close_timer.timeout.connect(self.close)
        self.setWindowTitle("SecurePass")
        self.setWidgetResizable(True)
        body = QWidget()
        self.setWidget(body)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)
        icon = QIcon(str(Path(__file__).parents[1] / "resources/icon.png"))
        self.setWindowIcon(icon)
        logo = QLabel()
        logo.setPixmap(icon.pixmap(QSize(48, 48)))
        logo.setFixedWidth(52)
        brand = QLabel("SecurePass")
        brand.setObjectName("brand")
        layout.addWidget(
            row(
                logo,
                brand,
                QLabel(__version__),
                button("⚙  Ajustes", self.settings, "Configuración (Ctrl+,)"),
                button("Ayuda", self.help, "Ayuda y créditos (F1)"),
            )
        )
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        generator = QWidget()
        self.tabs.addTab(generator, "Generar")
        box = QVBoxLayout(generator)
        box.setSpacing(12)
        self.output = field("Resultado", True)
        self.output.setMaxLength(2048)
        self.output.setReadOnly(True)
        self.output.setObjectName("result")
        self.show_secret = button("Mostrar", self.reveal)
        self.show_secret.setCheckable(True)
        box.addWidget(self.output)
        self.go = button(
            "↻  Generar", self.generate, "Generar o regenerar (Ctrl+G / Ctrl+R)"
        )
        self.go.setObjectName("primary")
        self.cancel_button = button("Cancelar", self.cancel)
        self.cancel_button.hide()
        self.copy_button = button("Copiar", self.copy, "Copiar (Ctrl+C)")
        self.export_button = button("Exportar TXT", self.save)
        box.addWidget(
            row(
                self.go,
                self.show_secret,
                self.cancel_button,
                self.copy_button,
                self.export_button,
            )
        )
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setRange(0, 128)
        self.anim = QPropertyAnimation(self.bar, b"value", self)
        self.anim.setDuration(180)
        box.addWidget(self.bar)
        self.info = QLabel()
        box.addWidget(self.info)
        self.modes = QTabWidget()
        box.addWidget(self.modes)
        forms = []
        for title in ("Contraseña", "Frase", "PIN"):
            page = QWidget()
            self.modes.addTab(page, title)
            forms.append(QFormLayout(page))
        pw, ph, pin = forms
        self.length = spin("Longitud", 4, 256, self.prefs.length)
        pw.addRow("Longitud", self.length)
        self.groups = options("Mayúsculas", "Minúsculas", "Números", "Símbolos")
        for item, enabled in zip(self.groups, self.prefs.groups, strict=True):
            item.setChecked(enabled)
        pw.addRow(row(*self.groups))
        self.extra = field("Añadir caracteres")
        self.exclude = field("Excluir caracteres")
        pw.addRow(row(self.extra, self.exclude))
        self.rules = options(
            "Excluir ambiguos",
            "Exigir cada categoría",
            "Sin repeticiones seguidas",
            "Evitar secuencias",
        )
        pw.addRow(row(*self.rules[:2]))
        pw.addRow(row(*self.rules[2:]))
        self.words = spin("Palabras", 3, 12, 10)
        self.sep = field("Separador")
        self.sep.setMaxLength(8)
        self.sep.setText("-")
        ph.addRow("Palabras", self.words)
        ph.addRow("Separador", self.sep)
        self.suffix = options("Inicial mayúscula", "Añadir dígito", "Añadir símbolo")
        ph.addRow(row(*self.suffix))
        self.digits = spin("Dígitos", 4, 32, 6)
        pin.addRow("Dígitos", self.digits)
        self.count = spin("Cantidad", 1, 1000, 1)
        box.addWidget(row(QLabel("Cantidad por lote"), self.count))
        self.warning = QLabel()
        box.addWidget(self.warning)
        self.table = Table()
        self.table.hide()
        self.table.currentCellChanged.connect(self.selected)
        box.addWidget(self.table)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        box.addStretch()
        analyzer = QWidget()
        self.tabs.addTab(analyzer, "Analizar")
        form = QVBoxLayout(analyzer)
        self.input = field("Contraseña para analizar", True)
        # Qt cuenta unidades UTF-16. Se reserva un carácter completo adicional.
        self.input.setMaxLength(2 * (256 + 1))
        self.report = QLabel()
        self.report.setWordWrap(True)
        form.addWidget(
            QLabel("Análisis local · La estimación no garantiza la seguridad.")
        )
        form.addWidget(self.input)
        form.addWidget(
            row(button("Analizar", self.inspect), button("Borrar", self.input.clear))
        )
        form.addWidget(self.report)
        form.addStretch()
        self.input.textChanged.connect(self.report.clear)
        memory = QWidget()
        self.tabs.addTab(memory, "Historial")
        history = QVBoxLayout(memory)
        self.remember = QCheckBox(
            "Recordar los últimos 100 resultados durante esta sesión"
        )
        history.addWidget(self.remember)
        self.history = Table()
        history.addWidget(self.history)
        self.history_show = QCheckBox("Mostrar historial")
        self.history_show.toggled.connect(self.refresh_history)
        history.addWidget(self.history_show)
        history.addWidget(
            row(button("Copiar fila", self.copy), button("Vaciar", self.clear_history))
        )
        self.remember.toggled.connect(self.clear_history)
        for key, slot in [
            ("Ctrl+G", self.generate),
            ("Ctrl+R", self.generate),
            ("Ctrl+C", self.copy),
            ("Ctrl+,", self.settings),
            ("F1", self.help),
            ("Ctrl+Q", self.close),
        ]:
            QShortcut(key, self, slot)
        for control in (self.length, self.words, self.digits):
            control.valueChanged.connect(self.warn)
        self.modes.currentChanged.connect(self.warn)
        self.modes.currentChanged.connect(self.mode_changed)
        self.tabs.currentChanged.connect(self.conceal)
        self.language = Language(body)
        self.status_message = ""
        self.status_args: tuple[int, ...] = ()
        self.apply_language()
        QApplication.styleHints().colorSchemeChanged.connect(self.restyle)
        themes.apply(self.prefs.theme)
        self.restyle()
        for target in (self.table, self.output, self.history):
            target.installEventFilter(self)
        self.output.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.resize(690, 615)
        self.generate()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if isinstance(event, QKeyEvent) and event.matches(
            QKeySequence.StandardKey.Copy
        ):
            if event.type() == QEvent.Type.ShortcutOverride:
                event.accept()
                return True
            if event.type() == QEvent.Type.KeyPress:
                self.copy()
                return True
        return super().eventFilter(watched, event)

    def text_for(self, message: str) -> str:
        return translate(message, self.prefs.language)

    def apply_language(self) -> None:
        self.language.apply(self.prefs.language)
        for table in (self.table, self.history):
            table.setHorizontalHeaderLabels(
                [self.text_for("Selecciona una fila para copiar")]
            )
        self.update_visibility_label()
        self.warn()
        self.selected()
        self.set_status(self.status_message, *self.status_args)
        if self.report.text():
            self.inspect()

    def set_status(self, message: str, *args: int) -> None:
        self.status_message = message
        self.status_args = args
        self.status.setText(self.text_for(message).format(*args))

    def update_visibility_label(self) -> None:
        label = self.text_for("Ocultar" if self.show_secret.isChecked() else "Mostrar")
        self.show_secret.setText(label)
        self.show_secret.setToolTip(label)

    def restyle(self) -> None:
        self.setStyleSheet(themes.style(self.prefs.theme))

    def warn(self) -> None:
        short = (
            self.length.value() < 12,
            self.words.value() < 9,
            self.digits.value() < 6,
        )[self.modes.currentIndex()]
        self.warning.setText(
            self.text_for("Longitud corta. Auméntala si el servicio lo permite.")
            if short
            else ""
        )

    def conceal(self) -> None:
        if self.show_secret.isChecked():
            self.show_secret.setChecked(False)
            self.reveal()
        self.history_show.setChecked(False)

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and self.isMinimized():
            self.conceal()

    def mode_changed(self) -> None:
        self.clear_results()
        self.set_status("Pulsa Generar para obtener un resultado.")

    def enable_actions(self, enabled: bool) -> None:
        for control in (self.copy_button, self.export_button, self.show_secret):
            control.setEnabled(enabled)

    def clear_results(self) -> None:
        self.enable_actions(False)
        self.show_secret.setChecked(False)
        self.table.fill([])
        self.table.hide()
        self.reveal()
        self.output.clear()
        self.info.clear()
        self.anim.stop()
        self.bar.setValue(0)

    def generate(self) -> None:
        if self.worker is not None or self.closing:
            return
        self.tabs.setCurrentIndex(0)
        enabled = [item.isChecked() for item in self.groups]
        recipe = (
            Password(
                self.length.value(),
                tuple(g for g, on in zip(GROUPS, enabled, strict=True) if on),
                self.extra.text(),
                self.exclude.text(),
                *[r.isChecked() for r in self.rules],
            ),
            Phrase(
                self.words.value(),
                self.sep.text(),
                *[r.isChecked() for r in self.suffix],
            ),
            Pin(self.digits.value()),
        )[self.modes.currentIndex()]
        self.clear_results()
        self.cancelled = False
        self.set_status("Generando…")
        self.go.setEnabled(False)
        self.modes.setEnabled(False)
        self.count.setEnabled(False)
        self.cancel_button.setVisible(self.count.value() > 1)
        self.cancel_button.setEnabled(True)
        self.worker = Worker(recipe, self.count.value())
        self.worker.ready.connect(self.display)
        self.worker.progress.connect(self.progress)
        self.worker.failed.connect(self.failure)
        self.worker.finished.connect(self.finished)
        self.worker.start()

    def progress(self, done: int, total: int) -> None:
        if not self.cancelled:
            self.set_status("Generando · {} de {}", done, total)

    def cancel(self) -> None:
        if self.worker:
            self.cancelled = True
            self.worker.requestInterruption()
            self.cancel_button.setEnabled(False)
            self.set_status("Generación cancelada.")

    def failure(self, message: str) -> None:
        if not self.cancelled:
            self.set_status(message)

    def finished(self) -> None:
        self.worker = None
        self.cancel_button.hide()
        self.go.setEnabled(True)
        self.modes.setEnabled(True)
        self.count.setEnabled(True)

    def display(self, values: list[Result]) -> None:
        if self.closing or self.cancelled:
            return
        self.cancel_button.hide()
        if self.worker and isinstance(self.worker.recipe, Password):
            recipe = self.worker.recipe
            if recipe.groups:
                self.prefs.length = recipe.length
                self.prefs.groups = [group in recipe.groups for group in GROUPS]
                self.prefs.save()
        self.enable_actions(True)
        self.table.fill(values, self.show_secret.isChecked())
        self.table.setVisible(len(values) > 1)
        self.selected()
        if self.remember.isChecked():
            self.history.fill(
                (values[::-1] + self.history.values)[:100],
                self.history_show.isChecked(),
            )
        self.set_status("Resultados generados · {}", len(values))

    def selected(self) -> None:
        index = self.table.currentRow()
        if 0 <= index < len(self.table.values):
            result = self.table.values[index]
            self.output.setText(result.value)
            self.output.setCursorPosition(0)
            self.anim.stop()
            self.anim.setEndValue(min(128, int(result.bits)))
            self.anim.start()
            label = "Límite superior" if result.upper else "Entropía de generación"
            self.info.setText(
                f"{self.text_for(label)} · {result.bits:.1f} bits"
                + (" · " + self.text_for("Baja entropía") if result.bits < 60 else "")
            )

    def reveal(self) -> None:
        visible = self.show_secret.isChecked()
        self.update_visibility_label()
        self.output.setEchoMode(
            QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password
        )
        self.table.set_revealed(visible)

    def refresh_history(self) -> None:
        self.history.set_revealed(self.history_show.isChecked())

    def clear_history(self) -> None:
        self.history.fill([])

    def inspect(self) -> None:
        self.report.setText(analyze(self.input.text(), self.prefs.language))

    def copy(self) -> None:
        if self.tabs.currentIndex() == 1:
            return
        table = self.history if self.tabs.currentIndex() == 2 else self.table
        if table.currentRow() >= 0 and table.values:
            seconds = self.prefs.seconds
            if not self.clip.copy(table.values[table.currentRow()].value, seconds):
                self.set_status("No se pudo copiar al portapapeles.")
                return
            if seconds:
                self.set_status("Copiado · Intento de borrado en {} s", seconds)
            else:
                self.set_status("Copiado · Temporizador desactivado")

    def save(self) -> None:
        if not self.table.values:
            return
        if (
            QMessageBox.question(
                self,
                self.text_for("Exportar"),
                self.text_for(
                    "Se guardarán {} secretos en texto plano. ¿Continuar?"
                ).format(len(self.table.values)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        path, _ = QFileDialog.getSaveFileName(
            self,
            self.text_for("Crear archivo nuevo"),
            self.text_for("claves.txt"),
            self.text_for("Texto (*.txt)"),
        )
        if path:
            try:
                export(path, (r.value for r in self.table.values))
                self.set_status("Exportación completada.")
            except OSError:
                self.set_status(
                    "No se pudo escribir. Usa un nombre nuevo y comprueba los permisos."
                )

    def settings(self) -> None:
        tr = self.text_for
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("Configuración"))
        form = QFormLayout(dialog)
        language = QComboBox()
        language.setObjectName("language")
        language.addItem("Español", "es")
        language.addItem("English", "en")
        language.setCurrentIndex(language.findData(self.prefs.language))
        theme = QComboBox()
        for name in ("Automático", "Claro", "Oscuro"):
            theme.addItem(tr(name), name)
        theme.setCurrentIndex(theme.findData(self.prefs.theme))
        delay = QComboBox()
        for seconds in (0, 15, 30, 60):
            delay.addItem(
                tr("{} segundos").format(seconds) if seconds else tr("Desactivado"),
                seconds,
            )
        delay.setCurrentIndex(delay.findData(self.prefs.seconds))
        form.addRow(tr("Idioma"), language)
        form.addRow(tr("Tema"), theme)
        form.addRow(tr("Borrar próxima copia"), delay)
        form.addRow(
            QLabel(
                tr("Los gestores del portapapeles pueden guardar y restaurar copias.")
            )
        )
        form.addRow(button(tr("Aplicar"), dialog.accept))
        if dialog.exec():
            self.prefs.language = language.currentData()
            self.prefs.theme = theme.currentData()
            self.prefs.seconds = delay.currentData()
            self.prefs.save()
            self.apply_language()
            themes.apply(self.prefs.theme)
            self.restyle()
        dialog.deleteLater()

    def help(self) -> None:
        tr = self.text_for
        QMessageBox.information(
            self,
            tr("Ayuda y créditos"),
            "\n".join(
                [
                    f"SecurePass {__version__} · GPLv3",
                    f"{tr('Autor')}: Javier Cachón Garrido",
                    "javiercachon.com",
                    "contacto@javiercachon.es",
                    "",
                    tr("Elige el modo y pulsa Generar para aplicar los cambios."),
                    tr(
                        "Ctrl+G / Ctrl+R generar · Ctrl+C copiar · Ctrl+, ajustes · Ctrl+Q salir"
                    ),
                    tr(
                        "Los gestores del portapapeles pueden guardar y restaurar copias."
                    ),
                ]
            ),
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.close_timer.isActive():
            event.ignore()
            return
        if self.closing:
            super().closeEvent(event)
            return
        self.closing = True
        if self.worker:
            self.worker.requestInterruption()
            self.worker.wait()
        replaced = self.clip.clear()
        self.clear_history()
        self.clear_results()
        for editor in (self.input, self.extra, self.exclude, self.sep):
            editor.setText("")
        if replaced:
            # Atender peticiones del gestor de portapapeles sin bloquear Qt.
            self.setEnabled(False)
            event.ignore()
            self.close_timer.start(300)
            return
        super().closeEvent(event)
