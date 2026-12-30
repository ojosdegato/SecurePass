from PySide6.QtCore import QSettings


class Preferences:
    def __init__(self) -> None:
        self.store = QSettings("SecurePass", "SecurePass")
        self.theme = str(self.store.value("tema", "Automático"))
        if self.theme not in ("Automático", "Claro", "Oscuro"):
            self.theme = "Automático"
        self.language = "en" if self.store.value("idioma") == "en" else "es"
        self.seconds = self.number("segundos", 30, (0, 15, 30, 60))
        self.length = self.number("longitud", 20, range(4, 257))
        self.groups = [
            bool(self.store.value(str(i), True, type=bool)) for i in range(4)
        ]

        # Los caracteres personalizados no se guardan entre sesiones.
        if not any(self.groups):
            self.groups = [True] * 4

    def number(self, key: str, default: int, allowed: tuple[int, ...] | range) -> int:
        value = str(self.store.value(key, default))
        return int(value) if value in map(str, allowed) else default

    def save(self) -> None:
        self.store.setValue("tema", self.theme)
        self.store.setValue("idioma", self.language)
        self.store.setValue("segundos", self.seconds)
        self.store.setValue("longitud", self.length)
        for i, enabled in enumerate(self.groups):
            self.store.setValue(str(i), enabled)
