import pytest

from turkpii import Anonymizer, EntityType, detect

from .conftest import IBAN_A, IBAN_B, TCKN_A, TCKN_B, group4


def types_and_texts(text, **kwargs):
    kwargs.setdefault("names", "off")
    return [(e.type, e.text) for e in detect(text, **kwargs)]


class TestTCKNDetection:
    def test_in_sentence(self):
        assert types_and_texts(f"T.C. Kimlik No: {TCKN_A} olan kişi.") == [(EntityType.TCKN, TCKN_A)]

    def test_grouped(self):
        grouped = f"{TCKN_B[:3]} {TCKN_B[3:6]} {TCKN_B[6:9]} {TCKN_B[9:]}"
        assert types_and_texts(f"TCKN {grouped}") == [(EntityType.TCKN, grouped)]

    def test_prefix_letters_allowed(self):
        assert types_and_texts(f"TC:{TCKN_A}") == [(EntityType.TCKN, TCKN_A)]

    def test_invalid_checksum_ignored(self):
        assert types_and_texts("TC 12345678951") == []

    def test_invalid_checksum_masked_without_validation(self):
        assert types_and_texts("TC 12345678951", validate=False) == [(EntityType.TCKN, "12345678951")]

    @pytest.mark.parametrize("text", [f"9{TCKN_A}", f"{TCKN_A}9", f"Sipariş 0{TCKN_B[1:]}"])
    def test_not_inside_longer_numbers(self, text):
        assert all(t != EntityType.TCKN for t, _ in types_and_texts(text))

    def test_multiple(self):
        found = types_and_texts(f"{TCKN_A} ve {TCKN_B}")
        assert found == [(EntityType.TCKN, TCKN_A), (EntityType.TCKN, TCKN_B)]


class TestPhoneDetection:
    @pytest.mark.parametrize(
        "phone",
        [
            "0532 000 00 00",
            "05320000000",
            "+90 532 000 00 00",
            "+905320000000",
            "+90 (532) 000 00 00",
            "+90 (0) 532 000 00 00",
            "0090 532 000 00 00",
            "90 532 000 00 00",
            "0 (532) 000 00 00",
            "(0532) 000 00 00",
            "(532) 000 00 00",
            "0532-000-00-00",
            "0532.000.00.00",
            "532 000 0000",
            "0212 000 00 00",
            "(0216) 000 00 00",
            "0 312 000 00 00",
            "0850 000 00 00",
            "0800 000 00 00",
        ],
    )
    def test_formats(self, phone):
        assert types_and_texts(f"Bana {phone} numarasından ulaşın.") == [(EntityType.PHONE, phone)]

    def test_at_start_and_end(self):
        assert types_and_texts("05320000000") == [(EntityType.PHONE, "05320000000")]

    @pytest.mark.parametrize(
        "text",
        [
            "0123 000 00 00",  # invalid area code
            "Sipariş no: 1234567890",  # no valid area code
            "Tarih: 12.05.2024",
            "0532 000 00",  # too short
            "Hesap 05320000000123",  # part of a longer number
        ],
    )
    def test_not_phones(self, text):
        assert types_and_texts(text) == []

    def test_invalid_area_code_masked_without_validation(self):
        assert types_and_texts("0123 000 00 00", validate=False) == [(EntityType.PHONE, "0123 000 00 00")]

    def test_tckn_not_mistaken_for_phone(self):
        tckn = "23456789" + "0"  # build a TCKN starting with a valid area code
        from turkpii.validators import tckn_check_digits

        tckn = tckn + tckn_check_digits(tckn)
        assert types_and_texts(f"TC {tckn}") == [(EntityType.TCKN, tckn)]


class TestEmailDetection:
    @pytest.mark.parametrize(
        "email",
        [
            "ornek@example.com",
            "ayse.demir@ornek.com.tr",
            "a.b-c_d+etiket@alt.ornek.edu.tr",
            "ÖĞRENCİ@örnek.com.tr",
            "user123@example.co",
        ],
    )
    def test_valid(self, email):
        assert types_and_texts(f"E-posta: {email}, teşekkürler.") == [(EntityType.EMAIL, email)]

    def test_trailing_dot_not_included(self):
        assert types_and_texts("Yazın: ornek@example.com.") == [(EntityType.EMAIL, "ornek@example.com")]

    @pytest.mark.parametrize("text", ["ornek@", "@example.com", "ornek@example", "ornek at example dot com", "a@b.c"])
    def test_invalid(self, text):
        assert types_and_texts(text) == []

    def test_name_inside_email_not_masked_separately(self, gazetteer):
        result = gazetteer.anonymize("Ayse.Demir@example.com adresine yazın")
        assert result.text == "[EPOSTA] adresine yazın"


class TestIBANDetection:
    @pytest.mark.parametrize(
        "iban",
        [IBAN_A, group4(IBAN_A), IBAN_B.lower(), "-".join(group4(IBAN_B).split()), "TR05 000990000000000000000 1"],
    )
    def test_formats(self, iban):
        assert types_and_texts(f"IBAN: {iban} hesabına") == [(EntityType.IBAN, iban)]

    def test_invalid_checksum_ignored(self):
        bad = "TR00" + IBAN_A[4:]
        assert types_and_texts(f"IBAN {bad}") == []

    def test_invalid_checksum_masked_without_validation(self):
        bad = "TR00" + IBAN_A[4:]
        assert types_and_texts(f"IBAN {bad}", validate=False) == [(EntityType.IBAN, bad)]

    def test_iban_digits_not_reported_as_other_types(self):
        found = types_and_texts(f"{group4(IBAN_A)} ve {IBAN_B}")
        assert [t for t, _ in found] == [EntityType.IBAN, EntityType.IBAN]

    def test_wrong_length(self):
        assert types_and_texts(f"{IBAN_A}0") == []
        assert types_and_texts(IBAN_A[:-1]) == []


def test_only_selected_types():
    text = f"TC {TCKN_A}, tel 0532 000 00 00, IBAN {IBAN_A}, mail ornek@example.com"
    found = Anonymizer(entities=["TCKN", "iban"], names="off").detect(text)
    assert [e.type for e in found] == [EntityType.TCKN, EntityType.IBAN]


def test_exclude_types():
    text = f"TC {TCKN_A}, tel 0532 000 00 00"
    found = Anonymizer(exclude=["phone"], names="off").detect(text)
    assert [e.type for e in found] == [EntityType.TCKN]


def test_offsets_match_text():
    text = f"Ali: {TCKN_A} / +90 532 000 00 00 / ornek@example.com / {group4(IBAN_A)}"
    for ent in detect(text, names="gazetteer"):
        assert text[ent.start : ent.end] == ent.text
