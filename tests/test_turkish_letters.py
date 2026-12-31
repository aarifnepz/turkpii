"""Every Turkish letter must work in names, however the text stores it."""

import unicodedata

import pytest

from turkpii import Anonymizer, deanonymize

NAMES = {
    "ğ": "Tuğba Doğan",
    "ü": "Gülay Akgün",
    "ş": "Ayşe Güneş",
    "ı": "Yıldız Yılmaz",
    "i": "Elif Demir",
    "ö": "Gökhan Aköz",
    "ç": "Gökçe Koç",
    "Ğ": "TUĞBA DOĞAN",
    "Ü": "Ümran Ünal",
    "Ş": "Şule Şahin",
    "I": "YILDIZ YILMAZ",
    "İ": "İsmail İnce",
    "Ö": "Özge Öztürk",
    "Ç": "Çağlar Çelik",
}


def split(text):
    """Store accents as separate characters, the way macOS file names do."""
    return unicodedata.normalize("NFD", text)


@pytest.mark.parametrize("form", [str, split], ids=["joined", "split"])
@pytest.mark.parametrize("letter", NAMES)
def test_letter_in_names(letter, form):
    assert all(letter in word for word in NAMES[letter].split())
    name = form(NAMES[letter])
    text = f"Merhaba, {name} aradı. {name}'a yazın."
    result = Anonymizer(names="gazetteer").anonymize(text)
    assert result.text == "Merhaba, [AD] aradı. [AD]'a yazın."
    assert [text[e.start : e.end] for e in result.entities] == [name, name]
    assert [e.text for e in result.entities] == [name, name]


def test_lowercased_dotted_i():
    # "ALİ".lower() in Python and JavaScript is "ali" plus U+0307.
    assert Anonymizer(names="gazetteer").anonymize("Merhaba, Ali\u0307 Yılmaz aradı.").text == "Merhaba, [AD] aradı."


def test_both_forms_get_the_same_pseudonym_and_round_trip():
    anon = Anonymizer(names="gazetteer", style="pseudonym")
    assert anon.anonymize("Şule Şahin aradı.").text == "[AD_1] aradı."
    text = split("Şule Şahin aradı, sonra Ümran Ünal yazdı.")
    result = anon.anonymize(text)
    assert result.text == "[AD_1] aradı, sonra [AD_2] yazdı."
    assert deanonymize(result.text, result.mapping) == text


@pytest.mark.parametrize(("style", "expected"), [("redact", "**** *****"), ("partial", "Ş*** Ş****")])
def test_split_accents_do_not_show_through(style, expected):
    assert Anonymizer(names="gazetteer", style=style).anonymize(split("Şule Şahin")).text == expected


def test_offsets_of_other_types_after_split_accents():
    text = split("Şule Şahin, güncel e-posta: şule@example.com, TC 10000000146.")
    result = Anonymizer(names="gazetteer").anonymize(text)
    assert result.text == split("[AD], güncel e-posta: [EPOSTA], TC [TCKN].")
    assert all(text[e.start : e.end] == e.text for e in result.entities)
