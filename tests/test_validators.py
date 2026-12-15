import pytest

from turkpii.validators import (
    iban_check_digits,
    is_valid_iban,
    is_valid_tckn,
    is_valid_tr_iban,
    is_valid_tr_phone,
    normalize_tr_phone,
    tckn_check_digits,
)

from .conftest import IBAN_A, IBAN_B, TCKN_A, TCKN_B, group4, make_tckn


class TestTCKN:
    @pytest.mark.parametrize("value", [TCKN_A, TCKN_B, make_tckn("987654321"), "123 456 789 50"])
    def test_valid(self, value):
        assert is_valid_tckn(value)

    def test_known_values(self):
        assert TCKN_A == "10000000146"
        assert TCKN_B == "12345678950"

    @pytest.mark.parametrize(
        "value, reason",
        [
            ("02345678950", "starts with 0"),
            ("12345678940", "wrong 10th digit"),
            ("12345678951", "wrong 11th digit"),
            ("1234567895", "10 digits"),
            ("123456789501", "12 digits"),
            ("1234567895a", "not a digit"),
            ("", "empty"),
        ],
    )
    def test_invalid(self, value, reason):
        assert not is_valid_tckn(value), reason

    def test_check_digits_needs_nine_digits(self):
        with pytest.raises(ValueError):
            tckn_check_digits("12345")
        with pytest.raises(ValueError):
            tckn_check_digits("12345678x")

    def test_every_single_digit_change_is_caught_in_check_digits(self):
        # Changing the 10th or 11th digit must always break the checksum.
        for pos in (9, 10):
            for d in "0123456789":
                changed = TCKN_B[:pos] + d + TCKN_B[pos + 1 :]
                assert is_valid_tckn(changed) == (changed == TCKN_B)


class TestIBAN:
    @pytest.mark.parametrize(
        "value", [IBAN_A, IBAN_B, group4(IBAN_A), IBAN_A.lower(), "-".join(group4(IBAN_B).split())]
    )
    def test_valid_tr(self, value):
        assert is_valid_tr_iban(value)
        assert is_valid_iban(value)

    def test_known_value(self):
        assert IBAN_A == "TR050009900000000000000001"

    @pytest.mark.parametrize(
        "value",
        [
            IBAN_A[:-1] + ("2" if IBAN_A[-1] != "2" else "3"),  # changed last digit
            "TR00" + IBAN_A[4:],  # wrong check digits
            IBAN_A[:-1],  # 25 chars
            IBAN_A + "0",  # 27 chars
            "DE" + IBAN_A[2:],  # not TR
            "TR05000990000000000000000A",  # letter in BBAN
        ],
    )
    def test_invalid_tr(self, value):
        assert not is_valid_tr_iban(value)

    def test_check_digits(self):
        assert iban_check_digits("TR", IBAN_A[4:]) == IBAN_A[2:4]

    def test_generic_iban_example(self):
        # Standard documentation example IBAN (not a real account).
        assert is_valid_iban("GB82 WEST 1234 5698 7654 32")
        assert not is_valid_iban("GB82 WEST 1234 5698 7654 33")
        assert not is_valid_iban("short")


class TestPhone:
    @pytest.mark.parametrize(
        "value, national",
        [
            ("05320000000", "5320000000"),
            ("+90 532 000 00 00", "5320000000"),
            ("0090 532 000 00 00", "5320000000"),
            ("905320000000", "5320000000"),
            ("(0212) 000 00 00", "2120000000"),
            ("5320000000", "5320000000"),
        ],
    )
    def test_normalize(self, value, national):
        assert normalize_tr_phone(value) == national

    @pytest.mark.parametrize(
        "value", ["0532 000 00 00", "0212 000 00 00", "0850 000 00 00", "0800 000 00 00", "0488 000 00 00"]
    )
    def test_valid(self, value):
        assert is_valid_tr_phone(value)

    @pytest.mark.parametrize(
        "value",
        [
            "0123 000 00 00",  # no such area code
            "0520 000 00 00",  # unused mobile range
            "0532 000 00 0",  # too short
            "0532 000 00 000",  # too long
            "12345",
        ],
    )
    def test_invalid(self, value):
        assert not is_valid_tr_phone(value)
