"""Checksum and format validators for Turkish identifiers.

These functions are pure and have no dependencies, so they are handy on their
own, for example to validate form input.
"""

from __future__ import annotations

import string

from ._text import digits_only

__all__ = [
    "LANDLINE_AREA_CODES",
    "MOBILE_PREFIXES",
    "SPECIAL_PREFIXES",
    "iban_check_digits",
    "is_plausible_tckn",
    "is_valid_iban",
    "is_valid_tckn",
    "is_valid_tr_iban",
    "is_valid_tr_phone",
    "normalize_tr_phone",
    "tckn_check_digits",
    "tr_phone_kind",
]


# --------------------------------------------------------------------------
# T.C. Kimlik Numarası
# --------------------------------------------------------------------------


def tckn_check_digits(first_nine: str) -> str:
    """Return the 10th and 11th digits for the first nine digits of a TCKN.

    Rules (official algorithm):

    * d10 = ((d1 + d3 + d5 + d7 + d9) * 7 - (d2 + d4 + d6 + d8)) mod 10
    * d11 = (d1 + d2 + ... + d10) mod 10
    """
    if len(first_nine) != 9 or not first_nine.isdigit():
        raise ValueError("first_nine must be exactly 9 digits")
    d = [int(c) for c in first_nine]
    odd = d[0] + d[2] + d[4] + d[6] + d[8]
    even = d[1] + d[3] + d[5] + d[7]
    d10 = (odd * 7 - even) % 10
    d11 = (sum(d) + d10) % 10
    return f"{d10}{d11}"


def is_valid_tckn(value: str) -> bool:
    """Check a T.C. Kimlik Numarası.

    Spaces are ignored. The number must have 11 digits, must not start with 0,
    and its 10th and 11th digits must match the official checksum.

    >>> is_valid_tckn("10000000146")
    True
    >>> is_valid_tckn("10000000147")
    False
    """
    compact = "".join(value.split())
    if len(compact) != 11 or not compact.isdigit() or compact[0] == "0":
        return False
    return compact[9:] == tckn_check_digits(compact[:9])


def is_plausible_tckn(value: str) -> bool:
    """Looser TCKN check: 11 digits, first digit not 0, last digit even.

    Every real TCKN passes this, and so do most mistyped ones, because the
    check digits are not verified. Use it when catching a typo matters more
    than avoiding false positives.

    >>> is_plausible_tckn("10000000148")
    True
    >>> is_plausible_tckn("10000000147")
    False
    """
    compact = "".join(value.split())
    return len(compact) == 11 and compact.isdigit() and compact[0] != "0" and compact[-1] in "02468"


# --------------------------------------------------------------------------
# IBAN
# --------------------------------------------------------------------------

_LETTER_VALUES = {ch: str(i) for i, ch in enumerate(string.ascii_uppercase, start=10)}

#: IBAN lengths per country. Only TR is used by the detector; the rest make
#: :func:`is_valid_iban` useful for the most common foreign IBANs too.
IBAN_LENGTHS = {
    "TR": 26,
    "DE": 22,
    "GB": 22,
    "FR": 27,
    "NL": 18,
    "AT": 20,
    "CH": 21,
    "IT": 27,
    "ES": 24,
    "BE": 16,
    "SE": 24,
    "NO": 15,
    "DK": 18,
    "PL": 28,
    "AZ": 28,
    "GE": 22,
    "CY": 28,
    "GR": 27,
    "BG": 22,
    "RO": 24,
    "AE": 23,
    "SA": 24,
    "QA": 29,
}


def _compact_iban(value: str) -> str:
    return "".join(ch for ch in value if ch.isalnum()).upper()


def _iban_mod97(compact: str) -> int:
    rearranged = compact[4:] + compact[:4]
    numeric = "".join(_LETTER_VALUES.get(ch, ch) for ch in rearranged)
    return int(numeric) % 97


def iban_check_digits(country: str, bban: str) -> str:
    """Compute the two IBAN check digits for ``country`` + ``bban``."""
    country = country.upper()
    bban = _compact_iban(bban)
    remainder = _iban_mod97(country + "00" + bban)
    return f"{98 - remainder:02d}"


def is_valid_iban(value: str) -> bool:
    """Validate any IBAN with a known length using the ISO 13616 mod-97 check."""
    compact = _compact_iban(value)
    if len(compact) < 15 or not compact[:2].isalpha() or not compact[2:4].isdigit():
        return False
    expected = IBAN_LENGTHS.get(compact[:2])
    if expected is not None and len(compact) != expected:
        return False
    if not compact[4:].isalnum():
        return False
    return _iban_mod97(compact) == 1


def is_valid_tr_iban(value: str) -> bool:
    """Validate a Turkish IBAN: ``TR`` + 2 check digits + 22 digits, mod-97 == 1.

    >>> is_valid_tr_iban("TR32 0001 0009 9900 0000 0000 01")
    False
    """
    compact = _compact_iban(value)
    if len(compact) != 26 or not compact.startswith("TR") or not compact[2:].isdigit():
        return False
    return _iban_mod97(compact) == 1


# --------------------------------------------------------------------------
# Phone numbers
# --------------------------------------------------------------------------

#: GSM operator prefixes (50x, 53x, 54x, 55x, 56x).
MOBILE_PREFIXES = frozenset(f"5{a}{b}" for a in "03456" for b in "0123456789")

#: Geographic landline area codes for the 81 provinces.
LANDLINE_AREA_CODES = frozenset(
    [
        "212",
        "216",
        "222",
        "224",
        "226",
        "228",
        "232",
        "236",
        "242",
        "246",
        "248",
        "252",
        "256",
        "258",
        "262",
        "264",
        "266",
        "272",
        "274",
        "276",
        "282",
        "284",
        "286",
        "288",
        "312",
        "318",
        "322",
        "324",
        "326",
        "328",
        "332",
        "338",
        "342",
        "344",
        "346",
        "348",
        "352",
        "354",
        "356",
        "358",
        "362",
        "364",
        "366",
        "368",
        "370",
        "372",
        "374",
        "376",
        "378",
        "380",
        "382",
        "384",
        "386",
        "388",
        "412",
        "414",
        "416",
        "422",
        "424",
        "426",
        "428",
        "432",
        "434",
        "436",
        "438",
        "442",
        "446",
        "452",
        "454",
        "456",
        "458",
        "462",
        "464",
        "466",
        "472",
        "474",
        "476",
        "478",
        "482",
        "484",
        "486",
        "488",
    ]
)

#: Non-geographic numbers: 850 (corporate), 800 (toll free).
SPECIAL_PREFIXES = frozenset({"850", "800"})


def normalize_tr_phone(value: str) -> str | None:
    """Return the 10-digit national form of a Turkish phone number, or ``None``.

    Accepts ``+90``, ``0090``, ``90`` and ``0`` prefixes and any spacing.

    >>> normalize_tr_phone("+90 (532) 000 00 00")
    '5320000000'
    """
    digits = digits_only(value)
    # "+90 (0) 532 ..." carries a redundant trunk zero after the country code.
    if digits.startswith("00900") and len(digits) == 15:
        digits = digits[5:]
    elif digits.startswith("900") and len(digits) == 13:
        digits = digits[3:]
    elif digits.startswith("0090") and len(digits) == 14:
        digits = digits[4:]
    elif digits.startswith("90") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return None
    return digits


def tr_phone_kind(value: str) -> str | None:
    """Return ``"mobile"``, ``"landline"``, ``"special"`` (850/800) or ``None``.

    >>> tr_phone_kind("0532 000 00 00"), tr_phone_kind("0212 000 00 00"), tr_phone_kind("0850 000 00 00")
    ('mobile', 'landline', 'special')
    """
    national = normalize_tr_phone(value)
    if national is None:
        return None
    prefix = national[:3]
    if prefix in MOBILE_PREFIXES:
        return "mobile"
    if prefix in LANDLINE_AREA_CODES:
        return "landline"
    if prefix in SPECIAL_PREFIXES:
        return "special"
    return None


def is_valid_tr_phone(value: str) -> bool:
    """Check that ``value`` is a plausible Turkish mobile or landline number."""
    return tr_phone_kind(value) is not None
