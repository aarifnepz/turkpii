"""Regex detectors for structured identifiers: TCKN, phone, e-mail, IBAN."""

from __future__ import annotations

import re
from typing import Iterable, List, Optional

from ..entities import Entity, EntityType
from ..validators import is_plausible_tckn, is_valid_tckn, is_valid_tr_iban, tr_phone_kind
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


TCKN_CHECKS = ("checksum", "lenient", "none")
PHONE_KINDS = ("mobile", "landline", "special")


class TCKNDetector(RegexDetector):
    """Finds T.C. Kimlik numbers.

    ``check`` decides which 11-digit numbers count:

    * ``"checksum"`` (default): the official 10th and 11th digit rules.
    * ``"lenient"``: first digit not 0 and last digit even. Catches mistyped
      numbers too, at the cost of more false positives.
    * ``"none"``: any 11 digits that do not start with 0.
    """

    def __init__(self, *, validate: bool = True, check: Optional[str] = None) -> None:
        if check is None:
            check = "checksum" if validate else "none"
        if check not in TCKN_CHECKS:
            raise ValueError(f"Unknown TCKN check {check!r}. Use one of: {', '.join(TCKN_CHECKS)}")
        self.check = check
        validator = {"checksum": is_valid_tckn, "lenient": is_plausible_tckn, "none": None}[check]
        super().__init__(EntityType.TCKN, TCKN_PATTERN, validator, validate=check != "none")


class PhoneDetector(RegexDetector):
    """Finds Turkish mobile, landline, 850 and 800 numbers.

    With ``validate=True`` the area code must be a real Turkish mobile prefix
    or province code. ``kinds`` limits which numbers are masked, e.g.
    ``kinds=["mobile"]`` leaves landlines such as a public switchboard alone.
    """

    def __init__(self, *, validate: bool = True, kinds: Optional[Iterable[str]] = None) -> None:
        self.kinds = frozenset(PHONE_KINDS if kinds is None else (k.strip().lower() for k in kinds))
        unknown = self.kinds - set(PHONE_KINDS)
        if unknown:
            raise ValueError(f"Unknown phone kind(s) {sorted(unknown)}. Use: {', '.join(PHONE_KINDS)}")
        restricted = self.kinds != frozenset(PHONE_KINDS)

        def check(value: str) -> bool:
            kind = tr_phone_kind(value)
            if kind is None:
                return not validate
            return kind in self.kinds

        # Kind filtering needs the validator even when validate=False.
        super().__init__(EntityType.PHONE, PHONE_PATTERN, check, validate=validate or restricted)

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
