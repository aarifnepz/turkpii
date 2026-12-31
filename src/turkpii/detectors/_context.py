"""Phrases around a word that show it is a person's name.

These rules let :class:`~turkpii.GazetteerNameDetector` find names that are not
in its list: form labels (``Ad Soyad: ...``), people introducing themselves
(``ben ...``, ``adım ...``), letter closings (``Saygılarımla,``) and
descriptions (``... adlı öğrenci``).

Patterns are matched on text without Turkish letters and in lowercase, so
``İmza``, ``IMZA`` and ``Imza`` are all ``imza``.
"""

from __future__ import annotations

import re
from typing import List, Tuple

from .._text import to_ascii, tr_lower

#: How many characters before a word are searched for a phrase.
WINDOW = 60

_FIELD_START = r"(?:^|[\n\r\t,;|•(\[/.]|\s[-–]\s|\s{2,})\s*(?:[-*•]\s*)?"
_FULL_NAME_LABEL = (
    r"(?:ad[iı]?n?[iı]?z?\s*(?:,|/|-|&|ve\s)?\s*soy\s?ad[iı]?n?[iı]?z?"
    r"|adim\s+soyadim|isim\s*(?:,|/|-|&|ve\s)?\s*soy\s?isim|ismi\s+soyismi)"
)
_OWNER = (
    r"(?:ogrenci|hasta|musteri|basvuran|basvuru sahibi|veli|anne|baba|es|yetkili|personel|calisan|danisan"
    r"|alici|gonderici|gonderen|kiraci|sigortali|yolcu|davaci|davali|vekil|uye|katilimci)(?:nin|nun|in|un)?"
)
_LABELS = (
    rf"(?:(?:{_OWNER}\s+)?(?:adi|ismi|soyadi|soyismi)|ad|isim|soyad|soyisim"
    r"|(?:anne|baba|kizlik) (?:adi|soyadi)|imza(?:layan)?|hazirlayan|duzenleyen|onaylayan|teslim (?:alan|eden)"
    r"|basvuran|gonderen|gonderici|alici|ilgili kisi|yetkili(?: kisi)?|irtibat kisisi|hasta|ogrenci|veli"
    r"|full name|name surname)"
)

# "Ad Soyad:" is clear anywhere. "Adı:" and "Hasta:" have to start a field, so
# that "Ürün Adı: Masa" is left alone.
_AFTER_LABEL = re.compile(
    rf"(?:(?:^|[^\w]){_FULL_NAME_LABEL}|{_FIELD_START}{_LABELS})\s*(?:\([^)\n]{{0,20}}\)\s*)?[:=]\s*[\"“']?$"
)
_AFTER_FULL_NAME_LABEL = re.compile(rf"(?:^|[^\w]){_FULL_NAME_LABEL}\s*(?:\([^)\n]{{0,20}}\)\s*)?[:=][ \t]*[\"“']?")

# "ilk adım", "2. adım" and "adım adım" are steps, not "my name".
_MY_NAME = re.compile(
    r"(?:(?:^|(?<!\d)[.,;:!?\n(\"“']\s*|\b(?:benim|merhaba|merhabalar|selam|selamlar|gunler|aksamlar|gunaydin|ve)\s+)adim"
    r"|\bismim|\bsoyadim|\bsoyismim)\s*[:,]?\s*[\"“']?$"
)
_THEIR_NAME = re.compile(
    r"\b(?:kizi|oglu|esi|anne|baba|kardesi|cocug?u|ogrenci|hasta|musteri|veli|hoca|danisan|calisan)"
    r"(?:m|miz|niz|n|si|sinin)?(?:in|un|nin|nun)?\s+(?:adi|ismi)\s*[:,]?\s*[\"“']?$"
)
_I_AM = re.compile(r"(?:^|[^\w])ben(?:iz)?,?\s+$")

_CLOSING = re.compile(
    r"(?:^|\n)[^\n]{0,30}\b(?:saygilarim(?:la|izla)|sevgilerim(?:le|izle)|saygilar|sevgiler|iyi calismalar"
    r"|iyi gunler|kolay gelsin|tesekkurler|tesekkur ederi[mz]|best regards|kind regards)\s*[,.!]?[ \t]*\r?\n\s*$"
)

_PERSON_NOUN = re.compile(
    r"\s+(?:adli|isimli|adindaki|ismindeki)\s+(?:(?:bir|kadin|erkek|eski|yeni|\d+ yasindaki)\s+){0,2}"
    r"(?:ogrenci|kisi|sahis|hasta|musteri|calisan|personel|kullanici|cocug?|cocuk|kadin|adam|vatandas|uye|yolcu"
    r"|arkadas|ogretmen|doktor|avukat|veli|danisan|supheli|magdur|sanik|tanik|surucu|genc)"
)

# "Ben Everton diyorum", "Ben Bilgisayar Mühendisliği öğrencisiyim": the verb
# comes straight after the capitalised words, so they are its object.
_FIRST_PERSON = re.compile(
    r"\s+[^\W\d_]*(?:yorum|yorduk|yordum|[iu]yim|[iu]yiz|siyim|liyim|luyum|[td][iu]m|mem|mam|r[iu]m|caktim|cagim|cegim|liyiz)"
    r"\b"
)
_COPULA = re.compile(r"['’](?:y?[iu]m|y?[iu]z)\b")
_SENTENCE_BREAK = re.compile(r"\s*(?:[.,;:!?)\n\r]|$)")


def fold(text: str) -> str:
    """Lowercase ``text`` and drop Turkish letters, keeping its length."""
    folded = to_ascii(tr_lower(text))
    if len(folded) == len(text):
        return folded
    return "".join(f if len(f := to_ascii(tr_lower(ch))) == 1 else " " for ch in text)


def is_labelled(before: str) -> bool:
    """``True`` when folded ``before`` ends in a form label such as ``ad soyad:``."""
    return _AFTER_LABEL.search(before) is not None


def is_introduced(before: str) -> bool:
    """``True`` after ``adım``, ``ismim`` or ``annemin adı``."""
    return _MY_NAME.search(before) is not None or _THEIR_NAME.search(before) is not None


def is_self(before: str, after: str, words: int) -> bool:
    """``True`` for ``ben Tuvana Korkmaz`` but not for ``ben Everton diyorum``.

    ``before`` and ``after`` are the folded text around the capitalised words.
    One word on its own must also end the clause, because ``ben`` is often
    followed by a place, a team or a language.
    """
    if _I_AM.search(before) is None:
        return False
    if _COPULA.match(after) or _SENTENCE_BREAK.match(after):
        return True
    if after[:1] in "'’":
        return False
    return words > 1 and _FIRST_PERSON.match(after) is None


def is_signature(before: str, after: str) -> bool:
    """``True`` for a line of its own right under ``Saygılarımla,``."""
    return re.match(r"[ \t]*(?:\r?\n|$)", after) is not None and _CLOSING.search(before) is not None


def is_described(after: str) -> bool:
    """``True`` before ``adlı öğrenci`` or ``isimli hasta``."""
    return _PERSON_NOUN.match(after) is not None


def full_name_fields(folded: str) -> List[Tuple[int, int]]:
    """Where the values of ``Ad Soyad:`` fields start, with the end of their line."""
    fields = []
    for m in _AFTER_FULL_NAME_LABEL.finditer(folded):
        end = folded.find("\n", m.end())
        fields.append((m.end(), len(folded) if end == -1 else end))
    return fields
