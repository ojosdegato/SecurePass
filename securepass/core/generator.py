"""Muestreo uniforme con rechazo acotado y recuento por inclusión-exclusión."""

import secrets
import string
from dataclasses import dataclass
from functools import cached_property
from itertools import combinations
from math import log2

from .sequences import SequenceSpace
from .words import WORDS

GROUPS = (
    string.ascii_uppercase,
    string.ascii_lowercase,
    string.digits,
    string.punctuation,
)
ROWS = (
    "abcdefghijklmnopqrstuvwxyz",
    "0123456789",
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
)
TRIPLES = {
    row[i : i + 3]
    for line in ROWS
    for row in (line, line[::-1])
    for i in range(len(row) - 2)
}


def sequence(value: str) -> bool:
    value = value.lower()
    return any(value[i : i + 3] in TRIPLES for i in range(len(value) - 2))


def check(n: int, low: int, high: int) -> None:
    if not low <= n <= high:
        raise ValueError(f"Elige un valor entre {low} y {high}.")


@dataclass(frozen=True)
class Result:
    value: str
    bits: float
    upper: bool = False


@dataclass(frozen=True)
class Password:
    length: int = 20
    groups: tuple[str, ...] = GROUPS
    extra: str = ""
    exclude: str = ""
    ambiguous: bool = False
    require: bool = False
    distinct: bool = False
    avoid: bool = False

    @cached_property
    def _space(self) -> tuple[str, list[set[str]], int, SequenceSpace | None]:
        """Preparar una sola vez el espacio de cada lote, sin guardar resultados."""
        check(self.length, 4, 256)
        banned = set(self.exclude + ("Il1|O0oS5B8" if self.ambiguous else ""))
        groups = [set(g) - banned for g in (*self.groups, self.extra) if g]
        pool = "".join(sorted(set().union(*groups)))
        if not pool or any(not c.isprintable() for c in pool):
            raise ValueError("Selecciona caracteres imprimibles disponibles.")
        required = [g for g in groups if len(g) != len(pool)] if self.require else []
        # El espacio principal se reutiliza para muestrear. Los subespacios
        # de inclusión-exclusión solo se necesitan para el recuento.
        space = None
        count = 0
        for size in range(len(required) + 1):
            for subset in combinations(required, size):
                alphabet = "".join(sorted(set(pool).difference(*subset)))
                if self.avoid and len(pool) <= 10:
                    if size == 0:
                        space = SequenceSpace(
                            pool, self.length, self.distinct, sequence
                        )
                        total = space.size
                    else:
                        total = SequenceSpace(
                            alphabet, self.length, self.distinct, sequence
                        ).size
                else:
                    n = len(alphabet)
                    total = n * (n - int(self.distinct)) ** (self.length - 1)
                count += (-1) ** size * total
        if count <= 0:
            raise ValueError(
                "Las categorías, exclusiones y longitud son incompatibles."
            )
        return pool, required, count, space

    def generate(self) -> Result:
        pool, required, count, space = self._space
        for _ in range(512):
            if space is not None:
                value = space.draw()
                if all(g.intersection(value) for g in required):
                    return Result(value, log2(count))
                continue
            chars = [secrets.choice(pool)]
            for _ in range(1, self.length):
                if self.distinct:
                    # Sustituir la opción prohibida por la última mantiene la uniformidad.
                    c = pool[secrets.randbelow(len(pool) - 1)]
                    chars.append(pool[-1] if c == chars[-1] else c)
                else:
                    chars.append(secrets.choice(pool))
            value = "".join(chars)
            if all(g.intersection(value) for g in required) and not (
                self.avoid and sequence(value)
            ):
                return Result(value, log2(count), self.avoid)
        raise ValueError(
            "No se encontró una solución en 512 intentos. Relaja las restricciones."
        )


@dataclass(frozen=True)
class Pin:
    length: int = 6

    def generate(self) -> Result:
        check(self.length, 4, 32)
        return Password(self.length, (string.digits,)).generate()


@dataclass(frozen=True)
class Phrase:
    length: int = 10
    separator: str = "-"
    capital: bool = False
    number: bool = False
    symbol: bool = False

    def generate(self) -> Result:
        check(self.length, 3, 12)
        if not self.separator or any(
            c.isalpha() or not c.isprintable() for c in self.separator
        ):
            raise ValueError("Usa un separador visible o espacio, sin letras.")
        words = [secrets.choice(WORDS) for _ in range(self.length)]
        value = self.separator.join(
            w.capitalize() if self.capital else w for w in words
        )
        bits = self.length * log2(len(WORDS))
        for enabled, alphabet in [
            (self.number, string.digits),
            (self.symbol, string.punctuation),
        ]:
            if enabled:
                value += secrets.choice(alphabet)
                bits += log2(len(alphabet))
        return Result(value, bits)
