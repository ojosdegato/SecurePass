"""Muestreo por índice de cadenas que no contienen triples prohibidos."""

import secrets
from collections.abc import Callable


class SequenceSpace:
    """Cuenta las continuaciones válidas para cada pareja final y longitud."""

    def __init__(
        self,
        alphabet: str,
        length: int,
        distinct: bool,
        forbidden: Callable[[str], bool],
    ) -> None:
        self.pairs = tuple(
            a + b for a in alphabet for b in alphabet if not distinct or a != b
        )
        self.next_pairs = {
            pair: tuple(
                pair[1] + c
                for c in alphabet
                if (not distinct or c != pair[1]) and not forbidden(pair + c)
            )
            for pair in self.pairs
        }
        # Al no quedar posiciones hay una única continuación, la cadena vacía.
        self.counts = [dict.fromkeys(self.pairs, 1)]
        for _ in range(length - 2):
            previous = self.counts[-1]
            self.counts.append(
                {
                    pair: sum(previous[nxt] for nxt in choices)
                    for pair, choices in self.next_pairs.items()
                }
            )
        self.size = sum(self.counts[-1].values())

    def draw(self) -> str:
        index = secrets.randbelow(self.size)
        choices = self.pairs
        result: list[str] = []
        for counts in reversed(self.counts):
            for pair in choices:
                if index < counts[pair]:
                    result.append(pair[1] if result else pair)
                    choices = self.next_pairs[pair]
                    break
                index -= counts[pair]
        return "".join(result)
