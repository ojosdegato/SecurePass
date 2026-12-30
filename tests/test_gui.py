import pytest

from securepass.gui.main_window import Window
from securepass.services.clipboard import Clipboard


def test_timer(qtbot):
    clip = Clipboard()
    clip.copy("demo", 15)
    assert clip.timer.interval() == 15000
    clip.timer.start(10)
    qtbot.waitUntil(lambda: clip.board.text() == "")
    clip.copy("demo", 30)
    clip.board.setText("otro")
    clip.clear()
    assert clip.board.text() == "otro"


def test_gui(qtbot):
    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    assert len(w.output.text()) == 20 and not w.history.values
    w.remember.setChecked(True)
    w.modes.setCurrentIndex(2)
    w.count.setValue(1000)
    w.go.click()
    qtbot.waitUntil(w.go.isEnabled)
    assert len(w.table.values) == 1000 and len(w.history.values) == 100
    w.table.setCurrentCell(5, 0)
    w.copy()
    assert w.clip.board.text() == w.table.values[5].value
    w.close()
    assert not w.history.values and not w.clip.board.text()


def test_shortcuts(qtbot):
    from PySide6.QtCore import Qt

    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    w.show_secret.click()
    w.output.selectAll()
    qtbot.keyClick(w.output, Qt.Key.Key_C, modifier=Qt.KeyboardModifier.ControlModifier)
    assert w.clip.timer.isActive() and w.clip.board.text() == w.output.text()
    w.tabs.setCurrentIndex(1)
    w.input.setText("123456")
    w.inspect()
    assert "común" in w.report.text()
    w.close()


def test_language_and_help(qtbot, monkeypatch):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QComboBox, QMessageBox

    from securepass.services.settings import Preferences

    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    original = w.output.text()
    w.input.setText("123456")
    w.inspect()
    w.show_secret.click()
    messages = []
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda parent, title, body: messages.append((title, body)),
    )

    def switch(code):
        def choose():
            dialog = QApplication.activeModalWidget()
            combo = dialog.findChild(QComboBox, "language")
            combo.setCurrentIndex(combo.findData(code))
            dialog.accept()

        QTimer.singleShot(0, choose)
        w.settings()
        assert Preferences().language == code
        assert w.output.text() == original
        w.help()
        assert "javiercachon.com" in messages[-1][1]
        assert "contacto@javiercachon.es" in messages[-1][1]

    switch("en")
    assert w.tabs.tabText(2) == "History"
    assert w.show_secret.text() == "Hide"
    assert w.extra.placeholderText() == "Add characters"
    assert "Common password" in w.report.text()
    assert "Generation entropy" in w.info.text()
    assert "Author: Javier Cachón Garrido" in messages[-1][1]
    switch("es")
    assert w.tabs.tabText(2) == "Historial"
    assert w.show_secret.text() == "Ocultar"
    assert "Autor: Javier Cachón Garrido" in messages[-1][1]
    assert "Contraseña común" in w.report.text()
    w.close()


def test_invalid_preferences_and_custom_only(qtbot):
    from securepass.services.settings import Preferences

    prefs = Preferences()
    prefs.groups = [False] * 4
    prefs.save()
    w = Window()
    qtbot.addWidget(w)
    qtbot.waitUntil(w.go.isEnabled)
    assert len(w.output.text()) == 20
    w.length.setValue(42)
    for group in w.groups:
        group.setChecked(False)
    w.generate()
    qtbot.waitUntil(w.go.isEnabled)
    assert not w.copy_button.isEnabled() and not w.export_button.isEnabled()
    assert Preferences().length == 20
    w.extra.setText("xy")
    w.generate()
    qtbot.waitUntil(w.go.isEnabled)
    assert len(w.output.text()) == 42 and set(w.output.text()) <= set("xy")
    assert all(Preferences().groups)
    w.close()


def test_conceal_and_mode_switch(qtbot):
    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    w.remember.setChecked(True)
    w.count.setValue(5)
    w.generate()
    qtbot.waitUntil(w.go.isEnabled)
    w.table.setCurrentCell(3, 0)
    w.show_secret.click()
    w.tabs.setCurrentIndex(2)
    assert not w.show_secret.isChecked()
    assert w.table.currentRow() == 3
    assert w.table.item(3, 0).text() == "••••••••"
    w.history.setCurrentCell(4, 0)
    w.history_show.setChecked(True)
    assert w.history.currentRow() == 4
    w.tabs.setCurrentIndex(0)
    assert not w.history_show.isChecked()
    w.modes.setCurrentIndex(2)
    assert not w.output.text() and not w.table.values
    assert not w.export_button.isEnabled()
    assert len(w.history.values) == 5
    w.close()


def test_batch_cancel_and_retry(qtbot):
    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    w.remember.setChecked(True)
    w.count.setValue(1000)
    w.generate()
    assert w.cancel_button.isVisible() and not w.modes.isEnabled()
    w.cancel_button.click()
    qtbot.waitUntil(w.go.isEnabled)
    assert not w.history.values and not w.table.values
    assert "cancelada" in w.status.text()
    w.count.setValue(2)
    w.generate()
    qtbot.waitUntil(w.go.isEnabled)
    assert len(w.table.values) == 2
    w.close()


def test_close_with_pending_results(qtbot):
    w = Window()
    qtbot.addWidget(w)
    w.remember.setChecked(True)
    w.close()
    qtbot.waitUntil(lambda: w.worker is None)
    assert not w.table.values and not w.output.text() and not w.history.values


def test_duplicate_clipboard_notification(qtbot):
    clip = Clipboard()
    assert clip.copy("demo", 15)
    clip.board.dataChanged.emit()
    assert clip.timer.isActive()
    clip.clear()
    assert clip.board.text() == ""


def test_replaced_clipboard_same_text(qtbot):
    clip = Clipboard()
    clip.copy("demo", 30)
    clip.board.setText("demo")
    clip.clear()
    assert clip.board.text() == "demo"
    clip.board.clear()


def test_clipboard_disabled_after_timed_copy(qtbot):
    clip = Clipboard()
    clip.copy("uno", 15)
    clip.copy("dos", 0)
    assert not clip.timer.isActive()
    clip.clear()
    assert not clip.board.text()


def test_analyzer_unicode_limit(qtbot):
    w = Window()
    qtbot.addWidget(w)
    w.input.setText("🔑" * 256)
    w.inspect()
    assert w.report.text().startswith("256 caracteres")
    for value in ("a" * 257, "🔑" * 300):
        w.input.setText(value)
        w.inspect()
        assert w.report.text() == "El analizador admite hasta 256 caracteres."
    w.close()


def test_invalid_settings(qtbot):
    from securepass.services.settings import Preferences

    prefs = Preferences()
    for key in ("tema", "idioma", "longitud", "segundos"):
        prefs.store.setValue(key, "invalid")
    restored = Preferences()
    assert restored.theme == "Automático" and restored.language == "es"
    assert restored.length == 20 and restored.seconds == 30


def test_clipboard_secret_hints(qtbot):
    clip = Clipboard()
    assert clip.copy("datos ficticios", 15)
    try:
        data = clip.board.mimeData()
        assert data.text() == "datos ficticios"
        assert bytes(data.data("application/x-copyq-secret")) == b"1"
        assert bytes(data.data("x-kde-passwordManagerHint")) == b"secret"
        assert bytes(data.data("application/x-kde-passwordManagerHint")) == b"secret"
    finally:
        clip.clear()


@pytest.mark.parametrize("backend", ["xcb", "wayland"])
def test_deferred_close_for_desktop_clipboard(qtbot, monkeypatch, backend):
    from PySide6.QtWidgets import QApplication

    monkeypatch.setattr(QApplication, "platformName", lambda: backend)
    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    w.copy()
    w.close()
    assert w.close_timer.isActive()
    assert not w.clip.board.text() and not w.output.text()
    assert not w.isEnabled()
    w.close()
    assert w.close_timer.isActive()
    qtbot.waitUntil(lambda: not w.isVisible())


def test_no_delay_on_external_copy(qtbot, monkeypatch):
    from PySide6.QtWidgets import QApplication

    monkeypatch.setattr(QApplication, "platformName", lambda: "wayland")
    w = Window()
    qtbot.addWidget(w)
    w.show()
    qtbot.waitUntil(w.go.isEnabled)
    w.copy()
    w.clip.board.setText("externo")
    w.close()
    assert not w.close_timer.isActive() and not w.isVisible()
    assert w.clip.board.text() == "externo"
    w.clip.board.clear()
