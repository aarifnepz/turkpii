import pytest

from turkpii import Allowlist, Anonymizer, Entity, EntityType, anonymize, is_plausible_tckn, tr_phone_kind
from turkpii.cli import main

from .conftest import TCKN_A


class TestLenientTCKN:
    def test_validator(self):
        assert is_plausible_tckn(TCKN_A)
        assert is_plausible_tckn("10000000148")  # wrong check digits, last digit even
        assert not is_plausible_tckn("10000000147")  # odd last digit
        assert not is_plausible_tckn("00000000146")  # leading zero
        assert not is_plausible_tckn("1000000014")  # 10 digits

    def test_mistyped_number_masked_only_in_lenient_mode(self):
        typo = "10000000148"
        assert anonymize(f"TC {typo}", names="off") == f"TC {typo}"
        assert anonymize(f"TC {typo}", names="off", tckn_check="lenient") == "TC [TCKN]"
        assert anonymize("TC 10000000147", names="off", tckn_check="lenient") == "TC 10000000147"

    def test_none_mode(self):
        assert anonymize("TC 10000000147", names="off", tckn_check="none") == "TC [TCKN]"

    def test_bad_mode(self):
        with pytest.raises(ValueError):
            Anonymizer(tckn_check="sometimes")

    def test_digits_inside_email_are_not_masked_as_tckn(self):
        # The e-mail wins as a whole instead of leaving "ali.[TCKN]@..." behind.
        out = anonymize(f"ali.{TCKN_A}@example.com", names="off", tckn_check="lenient")
        assert out == "[EPOSTA]"


class TestPhoneKinds:
    def test_kind(self):
        assert tr_phone_kind("0532 000 00 00") == "mobile"
        assert tr_phone_kind("+90 212 000 00 00") == "landline"
        assert tr_phone_kind("0850 000 00 00") == "special"
        assert tr_phone_kind("0123 000 00 00") is None

    def test_mobile_only(self):
        text = "Santral 0212 000 00 00, cep 0532 000 00 00, çağrı 0850 000 00 00"
        assert anonymize(text, names="off", phone_kinds=["mobile"]) == (
            "Santral 0212 000 00 00, cep [TELEFON], çağrı 0850 000 00 00"
        )

    def test_bad_kind(self):
        with pytest.raises(ValueError):
            Anonymizer(phone_kinds=["fax"])


class TestAllowlist:
    TEXT = (
        "Bilgi için bilgi@example.edu.tr, bim@destek.example.edu.tr veya 0212 000 00 00; "
        "öğrenci ahmet@gmail.example.com, 0532 000 00 00"
    )

    def test_public_contacts_stay(self):
        allow = Allowlist(domains=["example.edu.tr"], phones=["+90 (212) 000-00-00"])
        out = anonymize(self.TEXT, names="off", allowlist=allow)
        assert out == (
            "Bilgi için bilgi@example.edu.tr, bim@destek.example.edu.tr veya 0212 000 00 00; "
            "öğrenci [EPOSTA], [TELEFON]"
        )

    def test_domain_does_not_match_lookalike(self):
        allow = Allowlist(domains=["example.edu.tr"])
        assert anonymize("x@badexample.edu.tr", names="off", allowlist=allow) == "[EPOSTA]"

    def test_exact_email(self):
        allow = Allowlist(emails=["Bilgi@Example.edu.tr"])
        out = anonymize("bilgi@example.edu.tr ve kisi@example.edu.tr", names="off", allowlist=allow)
        assert out == "bilgi@example.edu.tr ve [EPOSTA]"

    def test_values_cover_names_and_numbers(self):
        allow = Allowlist(values=["Ahmet Yılmaz", TCKN_A])
        out = anonymize(f"AHMET YILMAZ ve Mehmet Kara, TC {TCKN_A}", names="gazetteer", allowlist=allow)
        assert out == f"AHMET YILMAZ ve [AD], TC {TCKN_A}"

    def test_from_dict(self):
        out = anonymize("bilgi@example.edu.tr", names="off", allowlist={"domains": ["example.edu.tr"]})
        assert out == "bilgi@example.edu.tr"
        with pytest.raises(ValueError):
            Allowlist.from_mapping({"hosts": ["x"]})
        with pytest.raises(TypeError):
            Anonymizer(allowlist=["example.edu.tr"])

    def test_empty_allowlist_is_falsy(self):
        assert not Allowlist()
        assert not Allowlist().allows(Entity(EntityType.EMAIL, 0, 5, "a@b.co"))

    def test_detect_skips_allowlisted(self):
        anon = Anonymizer(names="off", allowlist=Allowlist(phones=["0212 000 00 00"]))
        assert [e.text for e in anon.detect("0212 000 00 00 / 0532 000 00 00")] == ["0532 000 00 00"]


def test_cli_allowlist_and_kinds(monkeypatch, capsys):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("bilgi@example.edu.tr 0212 000 00 00 0532 000 00 00 10000000148"))
    main(["--names", "off", "--allow-domain", "example.edu.tr", "--phone-kinds", "mobile", "--tckn-check", "lenient"])
    assert capsys.readouterr().out == "bilgi@example.edu.tr 0212 000 00 00 [TELEFON] [TCKN]"
