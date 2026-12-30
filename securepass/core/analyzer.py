import re

from zxcvbn import zxcvbn

from ..i18n import translate
from .generator import sequence

WEAK = {
    "contraseña",
    "password",
    "123456",
    "admin",
    "qwerty",
    "tequiero",
    "hola123",
    "password1",
}


def analyze(value: str, language: str = "es") -> str:
    def tr(message: str) -> str:
        return translate(message, language)

    if len(value) > 256:
        return tr("El analizador admite hasta 256 caracteres.")
    if not value:
        return tr("Escribe una contraseña.")
    types = sum(
        any(test(c) for c in value)
        for test in (str.isupper, str.islower, str.isdigit, lambda c: not c.isalnum())
    )
    warnings = []
    if value.casefold() in WEAK:
        warnings.append("Contraseña común")
    if sequence(value):
        warnings.append("Secuencia común")
    if re.search(r"(.{2,})\1|(.)\2\2", value):
        warnings.append("Repetición")
    rating = "Sin puntuación para más de 72 caracteres"
    if len(value) <= 72:
        try:
            result = zxcvbn(value)
            if any(
                m["pattern"] == "dictionary" and m["dictionary_name"] == "passwords"
                for m in result["sequence"]
            ):
                warnings.append("Coincidencia con diccionario local")
            rating = tr("Estimación de zxcvbn · {}/4").format(result["score"])
        except ValueError, OverflowError, IndexError, RecursionError:
            rating = "Puntuación no disponible"
    summary = tr("{} caracteres · {} categorías").format(len(value), types)
    return f"{summary}\n{tr(rating)}\n" + " · ".join(map(tr, warnings))
