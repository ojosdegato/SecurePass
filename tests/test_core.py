from math import log2

import pytest

from securepass.core.analyzer import analyze
from securepass.core.generator import WORDS, Password, Phrase, Pin, sequence
from securepass.services.export import export


@pytest.mark.parametrize("n", [4, 20, 256])
def test_password(n):
    r = Password(
        n, require=True, distinct=True, avoid=True, ambiguous=True, exclude="!"
    ).generate()
    assert len(r.value) == n and not set(r.value) & set("Il1|O0oS5B8!")
    assert all(a != b for a, b in zip(r.value, r.value[1:], strict=False))
    assert r.upper and not sequence(r.value)
    assert all(
        any(test(c) for c in r.value)
        for test in (str.isupper, str.islower, str.isdigit, lambda c: not c.isalnum())
    )


@pytest.mark.parametrize(
    "recipe",
    [
        Password(3),
        Password(257),
        Password(groups=()),
        Password(groups=("x",), distinct=True),
        Password(groups=("x", "y"), require=True, exclude="x"),
        Pin(33),
        Phrase(2),
        Phrase(13),
        Phrase(separator="a"),
    ],
)
def test_invalid(recipe):
    with pytest.raises(ValueError):
        recipe.generate()


def test_count():
    assert Password(4, ("ab", "bc"), require=True).generate().bits == log2(79)
    assert Password(4, ("ab",), distinct=True).generate().bits == 1
    assert Password().generate().bits == log2(94**20)


@pytest.mark.parametrize("n", [4, 32])
def test_pin(n):
    r = Pin(n).generate()
    assert len(r.value) == n and r.value.isdigit() and r.bits == log2(10**n)


@pytest.mark.parametrize("n", [3, 12])
def test_phrase(n):
    r = Phrase(n, "-", True, True, True).generate()
    assert all(w.lower() in WORDS and w.istitle() for w in r.value[:-2].split("-"))
    assert r.bits == pytest.approx(n * log2(len(WORDS)) + log2(320))


def test_frequency_smoke():
    digits = "".join(Pin(32).generate().value for _ in range(100))
    assert all(200 < digits.count(c) < 450 for c in "0123456789")


def test_export(tmp_path):
    p = tmp_path / "test"
    export(str(p), ["uno", "dos"])
    assert p.read_text() == "uno\ndos" and p.stat().st_mode & 0o777 == 0o600
    with pytest.raises(FileExistsError):
        export(str(p), ["tres"])


def test_analysis():
    assert "común" in analyze("123456")
    assert "Repetición" in analyze("holaHolaHola")


@pytest.mark.parametrize("distinct", [True, False])
def test_sequence_space_exhaustive(monkeypatch, distinct):
    import itertools
    import secrets

    from securepass.core.sequences import SequenceSpace

    space = SequenceSpace("abc", 5, distinct, sequence)
    valid = [
        "".join(chars)
        for chars in itertools.product("abc", repeat=5)
        if not sequence("".join(chars))
        and (not distinct or all(a != b for a, b in itertools.pairwise(chars)))
    ]
    assert space.size == len(valid)
    indices = iter(range(space.size))
    monkeypatch.setattr(secrets, "randbelow", lambda n: next(indices))
    assert [space.draw() for _ in valid] == valid


def test_long_restricted_password():
    from itertools import pairwise

    recipe = Password(256, ("abc",), avoid=True, distinct=True, require=True)
    for _ in range(5):
        result = recipe.generate()
        assert len(result.value) == 256 and not sequence(result.value)
        assert all(a != b for a, b in pairwise(result.value))
        assert not result.upper and result.bits > 0


@pytest.mark.parametrize("distinct", [True, False])
def test_required_groups_with_sequence_filter(distinct):
    from itertools import pairwise, product

    groups = ("ab", "bc", "d")
    recipe = Password(5, groups, avoid=True, distinct=distinct, require=True)
    valid = {
        "".join(chars)
        for chars in product("abcd", repeat=5)
        if all(set(group).intersection(chars) for group in groups)
        and not sequence("".join(chars))
        and (not distinct or all(a != b for a, b in pairwise(chars)))
    }
    result = recipe.generate()
    assert result.value in valid
    assert not result.upper and result.bits == pytest.approx(log2(len(valid)))


def test_long_required_sequence_filter():
    result = Password(
        256, ("ab", "c"), avoid=True, distinct=True, require=True
    ).generate()
    assert len(result.value) == 256 and "c" in result.value
    assert not sequence(result.value) and not result.upper
