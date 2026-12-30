import os
from collections.abc import Iterable


def export(path: str, values: Iterable[str]) -> None:
    """Crear exclusivamente un archivo nuevo sin seguir enlaces."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        file.write("\n".join(values))
