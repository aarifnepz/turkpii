import re

import pytest

from turkpii import AnonymizationResult, Anonymizer, Entity, EntityType, MaskStyle, anonymize, deanonymize

from .conftest import IBAN_A, TCKN_A, TCKN_B, group4

TEXT = f"Ahmet Yılmaz (TC {TCKN_A}) 0532 000 00 00 numarasından aradı, mail: ahmet@example.com, IBAN: {group4(IBAN_A)}"


def test_tag_style_tr():
    out = anonymize(TEXT, names="gazetteer")
    assert out == "[AD] (TC [TCKN]) [TELEFON] numarasından aradı, mail: [EPOSTA], IBAN: [IBAN]"


def test_tag_style_en():
    out = anonymize(TEXT, names="gazetteer", labels="en")
    assert out == "[NAME] (TC [TCKN]) [PHONE] numarasından aradı, mail: [EMAIL], IBAN: [IBAN]"


def test_custom_labels():
    out = anonymize(f"TC {TCKN_A}", names="off", labels={"TCKN": "KIMLIK"})
    assert out == "TC [KIMLIK]"


def test_pseudonyms_are_consistent_and_reversible():
    anon = Anonymizer(style="pseudonym", names="gazetteer")
    text = f"Ahmet Yılmaz ve Zeynep Kaya. Sonra AHMET YILMAZ tekrar aradı. TC {TCKN_A}, {TCKN_B}, yine {TCKN_A}."
    result = anon.anonymize(text)
    assert result.text == "[AD_1] ve [AD_2]. Sonra [AD_1] tekrar aradı. TC [TCKN_1], [TCKN_2], yine [TCKN_1]."
    assert result.mapping["[AD_2]"] == "Zeynep Kaya"
    assert deanonymize(result.text, result.mapping) == text.replace("AHMET YILMAZ", "Ahmet Yılmaz")


def test_pseudonyms_persist_across_calls_until_reset():
    anon = Anonymizer(style="pseudonym", names="off")
    assert anon.anonymize("x@example.com").text == "[EPOSTA_1]"
    assert anon.anonymize("y@example.com ve X@example.com").text == "[EPOSTA_2] ve [EPOSTA_1]"
    anon.reset()
    assert anon.anonymize("y@example.com").text == "[EPOSTA_1]"


def test_same_phone_in_different_formats_gets_same_pseudonym():
    anon = Anonymizer(style="pseudonym", names="off")
    out = anon.anonymize("0532 000 00 00 / +90 532 000 0000 / 0533 000 00 00").text
    assert out == "[TELEFON_1] / [TELEFON_1] / [TELEFON_2]"


def test_hash_style_is_stable_with_salt():
    a = Anonymizer(style="hash", salt="gizli-anahtar", names="off").anonymize(f"TC {TCKN_A}")
    b = Anonymizer(style="hash", salt="gizli-anahtar", names="off").anonymize(f"Kimlik: {TCKN_A}")
    c = Anonymizer(style="hash", salt="baska-anahtar", names="off").anonymize(f"TC {TCKN_A}")
    assert re.fullmatch(r"TC \[TCKN_[0-9a-f]{8}\]", a.text)
    assert a.text.split()[-1] == b.text.split()[-1]
    assert a.text != c.text
    assert a.mapping == {a.text[3:]: TCKN_A}


def test_hash_style_random_salt_by_default():
    a = Anonymizer(style="hash", names="off").anonymize(f"TC {TCKN_A}").text
    b = Anonymizer(style="hash", names="off").anonymize(f"TC {TCKN_A}").text
    assert a != b


def test_redact_keeps_separators():
    out = anonymize("Tel: +90 532 000 00 00, mail ab@cd.com", names="off", style="redact")
    assert out == "Tel: +** *** *** ** **, mail **@**.***"


def test_redact_custom_char():
    out = anonymize(f"TC {TCKN_A}", names="off", style="redact", mask_char="X")
    assert out == "TC XXXXXXXXXXX"


def test_partial_style():
    anon = Anonymizer(style="partial", names="gazetteer")
    assert anon.anonymize(f"TC {TCKN_A}").text == "TC *********46"
    assert anon.anonymize("0532 000 00 12").text == "**** *** ** 12"
    assert anon.anonymize("ayse@example.com").text == "a***@example.com"
    assert anon.anonymize(group4(IBAN_A)).text == "TR** **** **** **** **** **00 01"
    assert anon.anonymize("Ahmet Yılmaz").text == "A**** Y*****"


def test_callable_style():
    out = anonymize(f"TC {TCKN_A}", names="off", style=lambda e: f"<{e.type.value.lower()}>")
    assert out == "TC <tckn>"


def test_bad_options():
    with pytest.raises(ValueError):
        Anonymizer(style="blur")
    with pytest.raises(ValueError):
        Anonymizer(labels="de")
    with pytest.raises(ValueError):
        Anonymizer(entities=["PASSPORT"])
    with pytest.raises(ValueError):
        Anonymizer(mask_char="**")


def test_result_object():
    result = Anonymizer(names="gazetteer").anonymize(TEXT)
    assert isinstance(result, AnonymizationResult)
    assert str(result) == result.text
    assert [e.type for e in result.entities] == [
        EntityType.PERSON,
        EntityType.TCKN,
        EntityType.PHONE,
        EntityType.EMAIL,
        EntityType.IBAN,
    ]
    data = result.to_dict()
    assert data["entities"][1]["type"] == "TCKN"
    assert data["mapping"] == {}  # tag style is not reversible


def test_text_without_pii_is_unchanged():
    text = "Bugün hava çok güzel, 3 elma ve 12.05.2024 tarihli fatura."
    assert anonymize(text, names="gazetteer") == text
    assert anonymize("", names="gazetteer") == ""


def test_custom_detector():
    class StudentNumberDetector:
        entity_type = EntityType.PERSON  # reuse a label, or map it in your own style

        def detect(self, text):
            return [
                Entity(EntityType.PERSON, m.start(), m.end(), m.group(), source="custom")
                for m in re.finditer(r"\b\d{2}[a-z]{3}\d{3}\b", text)
            ]

    anon = Anonymizer(names="off", entities=["PERSON"], detectors=[StudentNumberDetector()], labels={"PERSON": "OGRNO"})
    assert anon.anonymize("Öğrenci no: 25abc001").text == "Öğrenci no: [OGRNO]"


def test_call_alias():
    anon = Anonymizer(names="off")
    assert anon(f"TC {TCKN_A}").text == "TC [TCKN]"


def test_mask_style_enum_accepted():
    assert anonymize(f"TC {TCKN_A}", names="off", style=MaskStyle.PSEUDONYM) == "TC [TCKN_1]"


def test_long_mixed_document():
    lines = [f"{i}. kayıt: Mehmet Kara, tel 0532 000 00 {i:02d}, TC {TCKN_A}" for i in range(1, 51)]
    out = Anonymizer(style="pseudonym", names="gazetteer").anonymize("\n".join(lines)).text
    assert "Mehmet" not in out and TCKN_A not in out
    assert out.count("[AD_1]") == 50
    assert "[TELEFON_50]" in out
