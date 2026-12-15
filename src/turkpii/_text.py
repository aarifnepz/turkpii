"""Small Turkish-aware text helpers."""

from __future__ import annotations

_LOWER_MAP = str.maketrans({"I": "ı", "İ": "i"})
_UPPER_MAP = str.maketrans({"i": "İ", "ı": "I"})


def tr_lower(text: str) -> str:
    """Lowercase ``text`` using Turkish rules (``I`` -> ``ı``, ``İ`` -> ``i``)."""
    return text.translate(_LOWER_MAP).lower()


def tr_upper(text: str) -> str:
    """Uppercase ``text`` using Turkish rules (``i`` -> ``İ``, ``ı`` -> ``I``)."""
    return text.translate(_UPPER_MAP).upper()


def digits_only(text: str) -> str:
    """Return only the ASCII digits of ``text``."""
    return "".join(ch for ch in text if "0" <= ch <= "9")
