"""Regex detectors for structured identifiers: TCKN, phone, e-mail, IBAN."""

from __future__ import annotations

import re
from typing import List

from ..entities import Entity, EntityType
from ..validators import is_valid_tckn, is_valid_tr_iban, is_valid_tr_phone
from .base import RegexDetector

# 11 digits, first digit 1-9. Also accepts the 3-3-3-2 grouping some forms use.
TCKN_PATTERN = re.compile(r"(?<!\d)(?:[1-9]\d{10}|[1-9]\d{2} \d{3} \d{3} \d{2})(?!\d)")

# Turkish phone numbers. Prefix: +90, 0090, 90, 0, (0); area code may be in
# parentheses; groups may be separated by space, dot or dash.
PHONE_PATTERN = re.compile(
    r"""
    (?<![\w+])
    (?:
        (?:\+|00)\s?90[\s.-]?(?:\(0\)\s?)?
      | 90(?=[\s.-]?\(?[2-58]\d{2})[\s.-]?
      | \(?0\)?[\s.-]?
    )?
    \(?[1-9]\d{2}\)?
    [\s.-]?\d{3}
    [\s.-]?\d{2}
    [\s.-]?\d{2}
    (?!\d)
    """,
    re.VERBOSE,
)

# Practical e-mail pattern (not full RFC 5322). Unicode letters are allowed so
# that internationalised domains and Turkish characters are covered.
EMAIL_PATTERN = re.compile(r"(?<![\w.%+-])[\w%+-]+(?:\.[\w%+-]+)*@(?:[\w-]+\.)+[^\W\d_]{2,}(?![\w-])")

# TR + 2 check digits + 22 digits, with optional spaces or dashes.
IBAN_PATTERN = re.compile(r"(?<![\w])[Tt][Rr][ -]?\d{2}(?:[ -]?\d){22}(?!\d)")


class TCKNDetector(RegexDetector):
    """Finds T.C. Kimlik numbers and keeps only those with a valid checksum."""

    def __init__(self, *, validate: bool = True) -> None:
        super().__init__(EntityType.TCKN, TCKN_PATTERN, is_valid_tckn, validate=validate)


class PhoneDetector(RegexDetector):
    """Finds Turkish mobile, landline, 850 and 800 numbers.

    With ``validate=True`` the area code must be a real Turkish mobile prefix
    or province code.
    """

    def __init__(self, *, validate: bool = True) -> None:
        super().__init__(EntityType.PHONE, PHONE_PATTERN, is_valid_tr_phone, validate=validate)

    def detect(self, text: str) -> List[Entity]:
        entities = super().detect(text)
        # Trim stray separators the optional groups may have caught.
        cleaned: List[Entity] = []
        for ent in entities:
            start, end = ent.start, ent.end
            while start < end and text[start] in " .-":
                start += 1
            piece = text[start:end]
            if piece.count("(") != piece.count(")") and piece.startswith("("):
                start += 1
            cleaned.append(Entity(ent.type, start, end, text[start:end]))
        return cleaned


class EmailDetector(RegexDetector):
    """Finds e-mail addresses."""

    def __init__(self, *, validate: bool = True) -> None:
        super().__init__(EntityType.EMAIL, EMAIL_PATTERN, None, validate=validate)


class IBANDetector(RegexDetector):
    """Finds Turkish IBANs and keeps only those that pass the mod-97 check."""

    def __init__(self, *, validate: bool = True) -> None:
        super().__init__(EntityType.IBAN, IBAN_PATTERN, is_valid_tr_iban, validate=validate)
