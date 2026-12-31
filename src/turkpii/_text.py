"""Small Turkish-aware text helpers."""

from __future__ import annotations

import unicodedata
from typing import Dict, FrozenSet, Iterable, List, Optional, Tuple

_LOWER_MAP = str.maketrans({"I": "ı", "İ": "i"})
_UPPER_MAP = str.maketrans({"i": "İ", "ı": "I"})
_CIRCUMFLEX_MAP = str.maketrans("âîûÂÎÛ", "aiuAİU")
_ASCII_MAP = str.maketrans("ğüşıöçĞÜŞİÖÇ", "gusiocGUSIOC")


def tr_lower(text: str) -> str:
    """Lowercase ``text`` using Turkish rules (``I`` -> ``ı``, ``İ`` -> ``i``)."""
    return text.translate(_LOWER_MAP).lower()


def tr_upper(text: str) -> str:
    """Uppercase ``text`` using Turkish rules (``i`` -> ``İ``, ``ı`` -> ``I``)."""
    return text.translate(_UPPER_MAP).upper()


def to_ascii(text: str) -> str:
    """Write ``text`` without Turkish letters.

    >>> to_ascii("Ayşe Işık")
    'Ayse Isik'
    """
    return text.translate(_ASCII_MAP)


class WordList:
    """Lowercase Turkish words that also match when typed without Turkish letters.

    ``Ayse`` and ``AYSE`` match ``ayşe``. A Turkish letter that *is* typed must
    be the right one, so ``Alı`` does not match ``ali``.

    >>> words = WordList(["ayşe", "ali", "ismail"])
    >>> [w for w in ("Ayşe", "Ayse", "ALI", "Ismail", "Alı") if w in words]
    ['Ayşe', 'Ayse', 'ALI', 'Ismail']
    """

    def __init__(self, words: Iterable[str]) -> None:
        self.words: FrozenSet[str] = frozenset(words)
        self._by_ascii: Dict[str, List[str]] = {}
        for word in sorted(self.words):
            self._by_ascii.setdefault(to_ascii(word), []).append(word)

    def matches(self, word: str) -> List[str]:
        """The entries that ``word`` can stand for. An exact match wins."""
        word = word.translate(_CIRCUMFLEX_MAP)
        low = tr_lower(word)
        if low in self.words:
            return [low]
        entries = self._by_ascii.get(to_ascii(low), [])
        return [entry for entry in entries if _typed_as(word, entry)]

    def __contains__(self, word: str) -> bool:
        return bool(self.matches(word))


def _typed_as(word: str, entry: str) -> bool:
    """``True`` when each letter of ``word`` is that of ``entry``, or its ASCII form."""
    if len(word) != len(entry):
        return False
    for typed, letter in zip(word, entry, strict=True):
        if typed == "I":  # the Turkish capital of "ı" and the ASCII capital of "i"
            same = letter in "ıi"
        elif typed == "İ":
            same = letter == "i"
        else:
            same = tr_lower(typed) in (letter, to_ascii(letter))
        if not same:
            return False
    return True


def join_accents(text: str) -> str:
    """Join letters that are stored as a base letter plus a separate accent.

    ``ş`` can also be written as ``s`` and U+0327, which looks the same. Text
    from macOS and some PDFs is stored that way. ``i`` with an extra dot
    (U+0307), which many languages return for a lowercased ``İ``, becomes ``i``.

    >>> join_accents("s\\u0327") == "ş"
    True
    """
    return unicodedata.normalize("NFC", text).replace("i\u0307", "i")


def join_accents_with_offsets(text: str) -> Tuple[str, Optional[Tuple[List[int], List[int]]]]:
    """Like :func:`join_accents`, plus tables to map positions back to ``text``.

    A span ``start, end`` of the new text is ``starts[start], ends[end]`` in
    ``text``. The tables are ``None`` when nothing had to change.
    """
    if join_accents(text) == text:
        return text, None
    parts: List[str] = []
    starts: List[int] = []
    ends = [0]
    pos = 0
    while pos < len(text):
        stop = pos + 1
        while stop < len(text) and unicodedata.combining(text[stop]):
            stop += 1
        part = join_accents(text[pos:stop])
        parts.append(part)
        starts.extend([pos] * len(part))
        ends.extend([stop] * len(part))
        pos = stop
    starts.append(len(text))
    return "".join(parts), (starts, ends)


def digits_only(text: str) -> str:
    """Return only the ASCII digits of ``text``."""
    return "".join(ch for ch in text if "0" <= ch <= "9")
