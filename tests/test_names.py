import os

import pytest

from turkpii import EntityType, GazetteerNameDetector, TransformersNameDetector, transformers_available
from turkpii._text import to_ascii, tr_upper
from turkpii.data import AMBIGUOUS_NAMES, ASCII_AMBIGUOUS_NAMES, COMMON_NAMES, FIRST_NAMES
from turkpii.detectors.names import CombinedNameDetector, _chunks, build_name_detector


def names(text, **kwargs):
    return [e.text for e in GazetteerNameDetector(**kwargs).detect(text)]


class TestGazetteer:
    @pytest.mark.parametrize(
        "text, expected",
        [
            ("Ahmet Yılmaz toplantıya katıldı.", ["Ahmet Yılmaz"]),
            ("Bugün Ayşe ile konuştum.", ["Ayşe"]),
            ("Ayşe Nur Yılmaz-Kaya geldi.", ["Ayşe Nur Yılmaz-Kaya"]),
            ("Prof. Dr. Ayşe Demir derse girdi.", ["Ayşe Demir"]),
            ("Doç. Dr. Mehmet Kara", ["Mehmet Kara"]),
            ("Sayın Korkmaz, başvurunuz alındı.", ["Korkmaz"]),
            ("SAYIN Korkmaz", ["Korkmaz"]),
            ("Mehmet Bey ve Korkmaz Hanım geldi.", ["Mehmet", "Korkmaz"]),
            ("AHMET YILMAZ adına kayıt", ["AHMET YILMAZ"]),
            ("İsmail Özdemir ve Işıl Çelik", ["İsmail Özdemir", "Işıl Çelik"]),
            ("Can Yücel'in şiiri", ["Can Yücel"]),
            ("Görüşme Ahmet Yılmaz.", ["Ahmet Yılmaz"]),
            ("Ümit Kaya, Fırat ve Çiğdem geldi.", ["Ümit Kaya", "Fırat", "Çiğdem"]),
            ("Güneş Hanım ve Çağrı Demir aradı.", ["Güneş", "Çağrı Demir"]),
            ("Kâzım Demir", ["Kâzım Demir"]),
            # typed without (some) Turkish letters
            ("Bugun Ayse ile konustum.", ["Ayse"]),
            ("ISMAIL YILDIZ ve ALI CELIK", ["ISMAIL YILDIZ", "ALI CELIK"]),
            ("Ayşegul Yilmaz geldi.", ["Ayşegul Yilmaz"]),
            ("Sayin Ozturk, basvurunuz alindi.", ["Ozturk"]),
            ("Doc. Dr. Cagla Sahin", ["Cagla Sahin"]),
            ("Ozturk Hanim aradi.", ["Ozturk"]),
            ("Ayse Istanbul'a gitti.", ["Ayse"]),
        ],
    )
    def test_finds(self, text, expected):
        assert names(text) == expected

    def test_apostrophe_suffix_kept_out(self):
        text = "Ahmet'in dosyası Zeynep'e verildi."
        found = GazetteerNameDetector().detect(text)
        assert [e.text for e in found] == ["Ahmet", "Zeynep"]
        assert text[found[0].end] == "'"

    @pytest.mark.parametrize(
        "text",
        [
            "Deniz kenarında yürüdük.",  # ambiguous name used as a common word
            "Can sıkıntısı.",
            "Umut etmek güzel.",
            "Ahmet Yesevi Üniversitesi",  # institution
            "Deniz Kuvvetleri Komutanlığı",
            "ÖNEMLİ DUYURU",
            "Müdür Bey geldi.",  # role, not a name
            "İstanbul Ticaret Üniversitesi",
            "ahmet yılmaz",  # lowercase is not treated as a name
            "Çağrı Merkezi numaramız değişti.",  # common phrases, not name + surname
            "Cagri Merkezi numaramiz degisti.",
            "GÜNEŞ ENERJİSİ",
            "Ferdi Kaza Sigortası",
            "Gunes acti.",
            "Firat Universitesi",
            "Asli görev budur.",  # not Aslı
            "İlgin için teşekkürler.",  # not Ilgın
            "Ilgin icin tesekkurler.",
            "Alı al, moru mor.",  # a typed Turkish letter must be the right one
            "Doc. Number",
        ],
    )
    def test_ignores(self, text):
        assert names(text) == []

    @pytest.mark.parametrize("spell", [str, to_ascii], ids=["turkish", "ascii"])
    def test_every_listed_name(self, spell):
        for name in FIRST_NAMES:
            title = tr_upper(name[0]) + name[1:]
            for full in (spell(f"{title} Yılmaz"), spell(tr_upper(f"{name} yılmaz"))):
                assert names(f"Merhaba, {full} geldi.") == [full]
            if name not in AMBIGUOUS_NAMES | ASCII_AMBIGUOUS_NAMES:
                assert names(f"Bugün {spell(title)} geldi.") == [spell(title)]

    def test_names_from_every_region(self):
        assert names("Rojin, Zelal ve Umeyr geldi.") == ["Rojin", "Zelal", "Umeyr"]
        assert len(COMMON_NAMES) > 1100

    @pytest.mark.parametrize(
        "text",
        [
            "12 Eylül günü",
            "11 Eylül Cuma günü",
            "Orta Asya",
            "Ege kıyısı",
            "Dünya Kupası",
            "Toprak kaydı.",
            "Menderes Tekstil",
        ],
    )
    def test_dates_places_and_words_that_are_also_names(self, text):
        assert names(text) == []

    def test_ambiguous_names_are_listed_names(self):
        assert AMBIGUOUS_NAMES | ASCII_AMBIGUOUS_NAMES <= FIRST_NAMES

    def test_name_stops_before_city(self):
        assert names("Ali Ankara'ya gitti.") == ["Ali"]

    def test_title_word_not_masked(self):
        text = "Prof. Dr. Ayşe Demir"
        ent = GazetteerNameDetector().detect(text)[0]
        assert text[: ent.start] == "Prof. Dr. "

    def test_extra_names_and_stopwords(self):
        assert names("Tuvana Gökova geldi.") == []
        assert names("Tuvana Gökova geldi.", extra_names=["Tuvana"]) == ["Tuvana Gökova"]
        assert names("Ahmet Plaza", extra_stopwords=["plaza"]) == []

    def test_newline_breaks_name(self):
        assert names("Ahmet\nYılmaz") == ["Ahmet"]

    def test_entity_fields(self):
        ent = GazetteerNameDetector().detect("Ahmet Yılmaz")[0]
        assert ent.type is EntityType.PERSON
        assert ent.source == "gazetteer"
        assert (ent.start, ent.end) == (0, 12)


class TestContext:
    """Names that are not in the list, found from the words around them."""

    def test_example_name_is_not_listed(self):
        assert "tuvana" not in FIRST_NAMES

    @pytest.mark.parametrize(
        "text, expected",
        [
            # form labels
            ("Ad Soyad: Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("ADI SOYADI: TUVANA KORKMAZ", ["TUVANA KORKMAZ"]),
            ("Adi Soyadi : Tuvana Korkmaz  TC: 123", ["Tuvana Korkmaz"]),
            ("Ad Soyad (zorunlu): Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("Öğrenci Adı Soyadı: Tuvana Korkmaz, Bölümü: Hukuk", ["Tuvana Korkmaz"]),
            ("Adı: Tuvana\nSoyadı: Korkmaz", ["Tuvana", "Korkmaz"]),
            ("Kayıt için Ad Soyad: Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("İmza: Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("IMZA: Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            # the only place where lowercase text is a name
            ("ad soyad: tuvana korkmaz", ["tuvana korkmaz"]),
            ("ad soyad: ahmet yılmaz tel: 0532", ["ahmet yılmaz"]),
            # introductions
            ("Merhaba ben Tuvana, kayıt olamıyorum.", ["Tuvana"]),
            ("ben Tuvana Korkmaz kayıt olmak istiyorum", ["Tuvana Korkmaz"]),
            ("Ben Tuvana'yım.", ["Tuvana"]),
            ("Benim adım Tuvana", ["Tuvana"]),
            ("Adım Tuvana, soyadım Korkmaz.", ["Tuvana", "Korkmaz"]),
            ("Ismim Tuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("Kızımın adı Tuvana.", ["Tuvana"]),
            # closings and descriptions
            ("Saygılarımla,\nTuvana Korkmaz", ["Tuvana Korkmaz"]),
            ("İyi çalışmalar.\n\nTuvana Korkmaz\nBilgi İşlem", ["Tuvana Korkmaz"]),
            ("Tuvana Korkmaz adlı öğrenci dersi bıraktı.", ["Tuvana Korkmaz"]),
        ],
    )
    def test_finds(self, text, expected):
        assert names(text) == expected

    @pytest.mark.parametrize(
        "text",
        [
            "Ben Everton diyorum ama olmuyor.",
            "Ben Bilgisayar Mühendisliği öğrencisiyim.",
            "Ben Microsoft Office kullanıyorum.",
            "Ben Ankara'dan arıyorum.",
            "Ben Türk.",
            "Ben Türkçe bilmiyorum.",
            "İlk adım Kayıt ekranıdır.",
            "2. adım Başvuru",
            "Ürün Adı: Masa",
            "Şirket adı: Akdeniz Gıda",
            "ad soyad: belirtilmemiş",
            "Ad Soyad: zorunlu alan",
            "ad soyad: lütfen kimlikte yazdığı gibi eksiksiz girin",
            "Saygılarımla,\nİnsan Kaynakları",
            "Susuz Yaz adlı öykü",
            "Beş Şehir adlı kitap",
        ],
    )
    def test_ignores(self, text):
        assert names(text) == []

    def test_label_is_kept(self):
        text = "Ad Soyad: Tuvana Korkmaz"
        assert GazetteerNameDetector().detect(text)[0].start == len("Ad Soyad: ")

    def test_offsets_with_letters_that_change_length_in_lowercase(self):
        text = "ẞ İ̇ Ad Soyad: Tuvana Korkmaz"
        found = GazetteerNameDetector().detect(text)
        assert [text[e.start : e.end] for e in found] == ["Tuvana Korkmaz"]


class TestSurnames:
    """Unknown given names, found from the common surname after them."""

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("Tuvana Korkmaz aradı.", ["Tuvana Korkmaz"]),
            ("Dün Tuvana Kaya ile konuştum.", ["Tuvana Kaya"]),
            ("TUVANA ÖZTÜRK adına kayıt", ["TUVANA ÖZTÜRK"]),
            ("Tuvana Ozturk geldi.", ["Tuvana Ozturk"]),
            ("Tuvana Naz Korkmaz'ın dosyası", ["Tuvana Naz Korkmaz"]),
            ("Tuvana Hacıahmetoğlu geldi.", ["Tuvana Hacıahmetoğlu"]),
            ("Tuvana Haciahmetoglu geldi.", ["Tuvana Haciahmetoglu"]),
            ("Müşterimiz Tuvana Korkmaz aradı.", ["Tuvana Korkmaz"]),
            ("Müdürü Ahmet Kaya geldi.", ["Ahmet Kaya"]),  # the known name starts it
        ],
    )
    def test_finds(self, text, expected):
        assert names(text) == expected

    @pytest.mark.parametrize(
        "text",
        [
            "Büyük Kaya düştü.",
            "Paslanmaz Çelik boru",
            "Ereğli Demir Çelik",
            "Akdeniz Demir Sanayi",
            "Teşekkürler Kaya!",
            "Eğer Aslan gelirse",
            "Kutup Yıldızı",
            "Yeni Demir yolu",
            "CNN Yıldız",
            "Merkez Beyoğlu",
            "Çok Güzel",
            "Geriye Doğru",
            "Askerdeki Aslan",
        ],
    )
    def test_ignores(self, text):
        assert names(text) == []


class FakePipeline:
    """Stands in for a Hugging Face pipeline so these tests need no model."""

    def __init__(self, targets, label="PER", score=0.99, key="entity_group"):
        self.targets = targets
        self.label = label
        self.score = score
        self.key = key
        self.calls = []

    def __call__(self, text):
        self.calls.append(text)
        out = []
        for target in self.targets:
            idx = text.find(target)
            while idx != -1:
                out.append(
                    {self.key: self.label, "start": idx, "end": idx + len(target), "score": self.score, "word": target}
                )
                idx = text.find(target, idx + 1)
        out.append({self.key: "LOC", "start": 0, "end": 1, "score": 0.99, "word": "x"})
        return out


class TestTransformersDetector:
    def test_maps_person_entities(self):
        det = TransformersNameDetector(pipeline=FakePipeline(["Elif Şahin"]))
        found = det.detect("Toplantıda Elif Şahin vardı.")
        assert [(e.text, e.source) for e in found] == [("Elif Şahin", "ner")]

    def test_bio_labels(self):
        det = TransformersNameDetector(pipeline=FakePipeline(["Elif"], label="B-PER", key="entity"))
        assert [e.text for e in det.detect("Elif geldi")] == ["Elif"]

    def test_score_threshold(self):
        det = TransformersNameDetector(pipeline=FakePipeline(["Elif"], score=0.3), min_score=0.6)
        assert det.detect("Elif geldi") == []

    def test_apostrophe_and_subword_fixes(self):
        class Partial:
            def __call__(self, text):
                # Model returns a piece of the word plus the suffix.
                start = text.index("lif")
                return [{"entity_group": "PER", "start": start, "end": start + len("lif'in"), "score": 0.9}]

        det = TransformersNameDetector(pipeline=Partial())
        assert [e.text for e in det.detect("Bu Elif'in kitabı")] == ["Elif"]

    def test_adjacent_pieces_merged(self):
        det = TransformersNameDetector(pipeline=FakePipeline(["Elif", "Şahin"]))
        assert [e.text for e in det.detect("Elif Şahin geldi")] == ["Elif Şahin"]

    def test_long_text_is_chunked_with_correct_offsets(self):
        text = ("Bu bir dolgu cümlesidir. " * 80) + "Sonunda Elif Şahin geldi."
        fake = FakePipeline(["Elif Şahin"])
        det = TransformersNameDetector(pipeline=fake, max_chars=300)
        found = det.detect(text)
        assert len(fake.calls) > 1
        assert [text[e.start : e.end] for e in found] == ["Elif Şahin"]

    def test_empty_text(self):
        fake = FakePipeline(["x"])
        assert TransformersNameDetector(pipeline=fake).detect("   ") == []
        assert fake.calls == []


def test_chunks_cover_text():
    text = "kelime " * 500
    pieces = list(_chunks(text, 100))
    assert "".join(p for _, p in pieces) == text
    assert all(len(p) <= 100 for _, p in pieces)
    assert all(text[o : o + len(p)] == p for o, p in pieces)


class TestBuildNameDetector:
    def test_modes(self):
        assert build_name_detector("off") is None
        assert build_name_detector(None) is None
        assert build_name_detector(False) is None
        assert isinstance(build_name_detector("gazetteer"), GazetteerNameDetector)
        custom = GazetteerNameDetector()
        assert build_name_detector(custom) is custom

    def test_auto_falls_back(self):
        det = build_name_detector("auto")
        expected = TransformersNameDetector if transformers_available() else GazetteerNameDetector
        assert isinstance(det, expected)

    def test_bad_values(self):
        with pytest.raises(ValueError):
            build_name_detector("spacy")
        with pytest.raises(TypeError):
            build_name_detector(42)

    @pytest.mark.skipif(transformers_available(), reason="transformers is installed")
    def test_ner_without_dependency_explains_install(self):
        from turkpii import MissingDependencyError

        with pytest.raises(MissingDependencyError, match=r"turkpii\[ner\]"):
            build_name_detector("ner")

    def test_combined(self):
        det = CombinedNameDetector(TransformersNameDetector(pipeline=FakePipeline(["Elif"])), GazetteerNameDetector())
        texts = sorted({e.text for e in det.detect("Elif ve Ahmet Yılmaz")})
        assert texts == ["Ahmet Yılmaz", "Elif"]


def test_both_adds_the_rules_to_the_model():
    """The model misses one name, the rules miss the other."""
    text = "Ad Soyad: tuvana korkmaz, sorumlu Tuvana."
    model = TransformersNameDetector(pipeline=FakePipeline(["Tuvana"]))
    found = CombinedNameDetector(model, GazetteerNameDetector()).detect(text)
    assert {e.text for e in found} == {"Tuvana", "tuvana korkmaz"}


ner_model = pytest.mark.skipif(
    not (transformers_available() and os.environ.get("TURKPII_RUN_NER") == "1"),
    reason="set TURKPII_RUN_NER=1 with turkpii[ner] installed to run the real model",
)


@pytest.mark.ner
@ner_model
def test_real_ner_model():
    det = TransformersNameDetector()
    found = [e.text for e in det.detect("Dün Mustafa Kemal Öztürk ile Ankara'da buluştuk.")]
    assert any("Mustafa" in t and "Öztürk" in t for t in found)


@pytest.mark.ner
@ner_model
@pytest.mark.parametrize("text", ["Tuvana Gökova dün aradı.", "Toplantıya Tuvana Gökova da katıldı."])
def test_real_ner_model_finds_unlisted_names(text):
    assert names(text) == []  # neither word is in the lists
    assert any("Tuvana" in e.text for e in TransformersNameDetector().detect(text))
