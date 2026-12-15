"""Shared helpers. All test data is made up; none of it belongs to real people."""

from __future__ import annotations

import pytest

from turkpii.validators import iban_check_digits, tckn_check_digits


def make_tckn(first_nine: str) -> str:
    """Build a checksum-valid (but made-up) TCKN from nine digits."""
    return first_nine + tckn_check_digits(first_nine)


def make_tr_iban(bban: str) -> str:
    """Build a checksum-valid (but made-up) TR IBAN from a 22-digit BBAN."""
    assert len(bban) == 22
    return "TR" + iban_check_digits("TR", bban) + bban


def group4(value: str) -> str:
    return " ".join(value[i : i + 4] for i in range(0, len(value), 4))


# Made-up values used across tests.
TCKN_A = make_tckn("100000001")  # 10000000146
TCKN_B = make_tckn("123456789")  # 12345678950
IBAN_A = make_tr_iban("0009900000000000000001")  # TR05 0009 9000 0000 0000 0000 01
IBAN_B = make_tr_iban("0009900000000000000042")


@pytest.fixture
def gazetteer():
    from turkpii import Anonymizer

    return Anonymizer(names="gazetteer")
