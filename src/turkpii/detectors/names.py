"""Person-name detectors.

Two backends are provided:

* :class:`TransformersNameDetector` runs a Turkish NER model through Hugging
  Face ``transformers`` (install with ``pip install "turkpii[ner]"``).
* :class:`GazetteerNameDetector` needs no extra dependencies. It uses a list of
  common Turkish given names, titles (``Sayın``, ``Prof. Dr.``) and honorifics
  (``Bey``, ``Hanım``). It is fast and predictable but finds fewer names.

:func:`build_name_detector` picks one for you.
"""

from __future__ import annotations

import importlib.util
import re
from itertools import pairwise
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple, Union

from .._text import WordList, to_ascii, tr_lower
from ..data import (
    ACRONYMS,
    AMBIGUOUS_NAMES,
    ASCII_AMBIGUOUS_NAMES,
    COMPANY_WORDS,
    FIELD_WORDS,
    FIRST_NAMES,
    HONORIFICS_AFTER,
    NON_PERSON_WORDS,
    NOT_BEFORE_SURNAME,
    NOT_NAMES,
    NOT_SURNAMES,
    PLACE_NAMES,
    SURNAMES,
    TITLE_WORDS,
    TITLES_BEFORE,
)
from ..entities import Entity, EntityType
from . import _context

DEFAULT_NER_MODEL = "savasy/bert-base-turkish-ner-cased"

_WORD = re.compile(r"[^\W\d_]+(?:[.\-][^\W\d_]+)*\.?")
# "Doc." on its own is left out: in ASCII text it is usually short for "document".
_TITLES = set(TITLES_BEFORE) | ({to_ascii(t) for t in TITLES_BEFORE} - {"Doc."})
_TITLE_BEFORE = re.compile(
    r"(?:^|(?<=[\s(\"'“]))(?:"
    + "|".join(re.escape(t) for t in sorted(_TITLES, key=lambda t: (-len(t), t)))
    + r")(?:\s+(?:Dr\.|Prof\.|Do[çc]\.))*\s+$"
)
_TITLE_WORDS = WordList(TITLE_WORDS)
_HONORIFICS = WordList(HONORIFICS_AFTER)
_ACRONYMS = WordList(ACRONYMS)
_PLACES = WordList(PLACE_NAMES)
_NOT_SURNAMES = WordList(NOT_SURNAMES)
_NOT_NAMES = WordList(NOT_NAMES)
_FIELD_WORDS = WordList(FIELD_WORDS)
_SURNAMES = WordList(SURNAMES)
_NOT_BEFORE_SURNAME = WordList(NOT_BEFORE_SURNAME)
_COMPANY_WORDS = WordList(COMPANY_WORDS)
# Any "...oğlu" is a surname. Beyoğlu is also a district of İstanbul.
_OGLU = re.compile(r"(?!beyoglu)[a-z]{2,}oglu$")
# "İnsanlar", "Misafirimiz", "Askerdeki": inflected words, not given names.
_INFLECTED = re.compile(r"(?:[a-z]{2,}(?:lar|ler|lari|leri|[iu]m[iu]z|[iu]n[iu]z)|[a-z]{3,}[dt][ae](?:ki)?)$")
_APOSTROPHES = "'’‘`´"


class MissingDependencyError(ImportError):
    """Raised when an optional dependency (for example ``transformers``) is missing."""


def _is_capitalised(word: str) -> bool:
    return word[:1].isupper()


def _is_all_caps(word: str) -> bool:
    letters = [c for c in word if c.isalpha()]
    return bool(letters) and all(c.isupper() for c in letters)


def _is_surname(word: str) -> bool:
    return word in _SURNAMES or _OGLU.match(_context.fold(word)) is not None


class GazetteerNameDetector:
    """Dictionary and rule based Turkish name detector (no dependencies).

    A capitalised word starts a name when it is a known given name, follows a
    title such as ``Sayın`` or ``Prof. Dr.``, or comes before an honorific
    such as ``Bey`` or ``Hanım``. The text around it can show that too, for
    example ``Ad Soyad:``, ``ben``, ``adım`` or ``adlı öğrenci``, and so can a
    common surname right after it (``Tuvana Korkmaz``). Up to three
    following capitalised words are taken as further given names or the surname. Turkish case suffixes after
    an apostrophe (``Ahmet'in``) are left in the text. Words typed without
    Turkish letters (``Ayse Yilmaz``) match as well.
    """

    entity_type = EntityType.PERSON

    def __init__(
        self,
        *,
        extra_names: Iterable[str] = (),
        extra_stopwords: Iterable[str] = (),
        max_tokens: int = 4,
    ) -> None:
        self.first_names = FIRST_NAMES | {tr_lower(n) for n in extra_names}
        self.non_person = NON_PERSON_WORDS | {tr_lower(w) for w in extra_stopwords}
        self.max_tokens = max_tokens
        self._first_names = WordList(self.first_names)
        self._non_person = WordList(self.non_person)

    # -- helpers ---------------------------------------------------------------

    @staticmethod
    def _tokens(text: str) -> List[Tuple[int, int, str]]:
        tokens = []
        for m in _WORD.finditer(text):
            word = m.group()
            end = m.end()
            # "Dr." keeps its dot, a sentence-final "Yılmaz." does not.
            if word.endswith(".") and word[:-1] not in _TITLE_WORDS:
                word = word[:-1]
                end -= 1
            tokens.append((m.start(), end, word))
        return tokens

    @staticmethod
    def _adjacent(text: str, left: Tuple[int, int, str], right: Tuple[int, int, str]) -> bool:
        gap = text[left[1] : right[0]]
        return 0 < len(gap) <= 2 and gap.strip(" \t") == ""

    def _can_continue(self, word: str, first_all_caps: bool) -> bool:
        bare = word.rstrip(".")
        if any(bare in words for words in (_HONORIFICS, _TITLE_WORDS, _ACRONYMS, _PLACES)):
            return False
        if _is_all_caps(word):
            return len(word) >= 2 and (first_all_caps or len(word) >= 3)
        return _is_capitalised(word)

    @staticmethod
    def _is_ambiguous(word: str, matches: List[str]) -> bool:
        if all(m in AMBIGUOUS_NAMES for m in matches):
            return True
        return tr_lower(word) not in matches and any(m in ASCII_AMBIGUOUS_NAMES for m in matches)

    def _in_context(self, text: str, folded: str, run: List[Tuple[int, int, str]]) -> bool:
        """``True`` when the text around ``run`` shows that it is a name."""
        first = run[0][2].rstrip(".")
        if first in _PLACES or any(t[2].rstrip(".") in _NOT_NAMES for t in run):
            return False
        start, end = run[0][0], run[-1][1]
        before = folded[max(0, start - _context.WINDOW) : start]
        after = folded[end : end + _context.WINDOW]
        return (
            _context.is_labelled(before)
            or _context.is_introduced(before)
            or _context.is_self(before, after, len(run))
            or _context.is_described(after)
            or (len(run) > 1 and _context.is_signature(before, after))
        )

    def _before_surname(self, run: List[Tuple[int, int, str]]) -> bool:
        """``True`` for an unknown word before a common surname (``Tuvana Korkmaz``)."""
        words = [t[2].rstrip(".") for t in run]
        first = words[0]
        if len(words) < 2 or not any(_is_surname(w) for w in words[1:3]):
            return False
        if _is_surname(first) or first in _PLACES or first in _NOT_BEFORE_SURNAME or first in _HONORIFICS:
            return False
        # "Müdürü Remzi Kaya": the name starts at the word that is known.
        for word in words[1:-1]:
            if word in _NOT_BEFORE_SURNAME:
                return False
            matches = self._first_names.matches(word)
            if matches and not _is_surname(word) and not self._is_ambiguous(word, matches):
                return False
        if _is_all_caps(first) != _is_all_caps(words[1]) or _INFLECTED.match(_context.fold(first)):
            return False
        if any(tr_lower(a) == "demir" and tr_lower(b) == "çelik" for a, b in pairwise(words)):
            return False  # iron and steel
        return not any(w in _NOT_NAMES or w in _COMPANY_WORDS for w in words)

    def _lowercase_fields(self, folded: str, tokens: List[Tuple[int, int, str]]) -> List[Tuple[int, int]]:
        """Names typed in lowercase after ``Ad Soyad:``. Nowhere else is lowercase text a name."""
        spans = []
        for start, line_end in _context.full_name_fields(folded):
            run: List[Tuple[int, int, str]] = []
            for token in tokens:
                if token[0] < start:
                    continue
                if token[0] >= line_end or token[2] in _FIELD_WORDS:
                    break
                if (run and not self._adjacent(folded, run[-1], token)) or (not run and token[0] != start):
                    break
                run.append(token)
            if not 1 <= len(run) <= self.max_tokens or _is_capitalised(run[0][2]):
                continue
            if any(t[2] in _NOT_NAMES or t[2] in self._non_person for t in run):
                continue
            spans.append((run[0][0], run[-1][1]))
        return spans

    # -- main ------------------------------------------------------------------

    def detect(self, text: str) -> List[Entity]:
        tokens = self._tokens(text)
        folded = _context.fold(text)
        found: List[Entity] = []
        for s, e in self._lowercase_fields(folded, tokens):
            found.append(Entity(EntityType.PERSON, s, e, text[s:e], 0.7, "gazetteer"))
            tokens = [t for t in tokens if t[1] <= s or t[0] >= e]
        i = 0
        n = len(tokens)
        while i < n:
            start, _end, word = tokens[i]
            bare = word.rstrip(".")
            if not _is_capitalised(word) or len(bare) < 2 or bare in _TITLE_WORDS or bare in _ACRONYMS:
                i += 1
                continue

            titled = _TITLE_BEFORE.search(text[max(0, start - 40) : start]) is not None
            matches = self._first_names.matches(bare)
            first_all_caps = _is_all_caps(word)

            j = i
            while (
                j + 1 < n
                and j - i + 1 < self.max_tokens
                and self._adjacent(text, tokens[j], tokens[j + 1])
                and self._can_continue(tokens[j + 1][2], first_all_caps)
            ):
                j += 1

            if any(t[2] in self._non_person for t in tokens[i : j + 1]):
                i = j + 1
                continue

            honorific = j + 1 < n and self._adjacent(text, tokens[j], tokens[j + 1]) and tokens[j + 1][2] in _HONORIFICS
            multi = j > i

            certain = titled or honorific or self._in_context(text, folded, tokens[i : j + 1])
            ok = certain
            if matches and not ok:
                after = tokens[i + 1][2] if multi else ""
                surname = multi and after not in _NOT_SURNAMES and after not in _COMPANY_WORDS
                ok = surname or not self._is_ambiguous(bare, matches)

            if not matches and not ok:
                ok = self._before_surname(tokens[i : j + 1])

            # A bare all-caps word ("ÖNEMLİ") is never a name on its own.
            if ok and first_all_caps and not multi and not certain:
                ok = False

            if ok:
                s, e = tokens[i][0], tokens[j][1]
                found.append(Entity(EntityType.PERSON, s, e, text[s:e], 0.7, "gazetteer"))
                i = j + 1
            else:
                i += 1
        return sorted(found, key=lambda entity: entity.start)


# ---------------------------------------------------------------------------
# Transformers (NER model) backend
# ---------------------------------------------------------------------------


def transformers_available() -> bool:
    """``True`` when ``transformers`` and a backend (``torch``) are importable."""
    return importlib.util.find_spec("transformers") is not None and importlib.util.find_spec("torch") is not None


def _chunks(text: str, max_chars: int) -> Iterator[Tuple[int, str]]:
    """Split ``text`` into pieces of at most ``max_chars``, on whitespace."""
    pos = 0
    length = len(text)
    while pos < length:
        if length - pos <= max_chars:
            yield pos, text[pos:]
            return
        cut = pos + max_chars
        window = text[pos:cut]
        split = max(window.rfind("\n"), window.rfind(". "), window.rfind(" "))
        if split <= 0:
            split = max_chars
        else:
            split += 1
        yield pos, text[pos : pos + split]
        pos += split


class TransformersNameDetector:
    """Find person names with a Turkish token-classification model.

    The default model is ``savasy/bert-base-turkish-ner-cased`` (BERTurk fine
    tuned for Turkish NER). Any Hugging Face model whose person label is
    ``PER`` or ``PERSON`` works.

    The model is downloaded and loaded the first time :meth:`detect` runs. You
    can also pass a ready ``pipeline`` (any callable that takes a string and
    returns dicts with ``entity_group``/``entity``, ``start``, ``end`` and
    ``score``), which is useful for sharing one model or for tests.
    """

    entity_type = EntityType.PERSON

    def __init__(
        self,
        model: str = DEFAULT_NER_MODEL,
        *,
        pipeline: Optional[Callable[[str], Sequence[Dict[str, Any]]]] = None,
        device: Union[int, str, None] = None,
        min_score: float = 0.6,
        max_chars: int = 1000,
        person_labels: Iterable[str] = ("PER", "PERSON"),
    ) -> None:
        self.model = model
        self.device = device
        self.min_score = min_score
        self.max_chars = max_chars
        self.person_labels = frozenset(label.upper() for label in person_labels)
        self._pipeline = pipeline

    def _get_pipeline(self) -> Callable[[str], Sequence[Dict[str, Any]]]:
        if self._pipeline is None:
            try:
                from transformers import pipeline  # type: ignore[import-not-found]
            except ImportError as exc:  # pragma: no cover - depends on environment
                raise MissingDependencyError(
                    'The NER name detector needs transformers and torch. Install them with: pip install "turkpii[ner]"'
                ) from exc
            kwargs: dict[str, Any] = {"model": self.model, "aggregation_strategy": "simple"}
            if self.device is not None:
                kwargs["device"] = self.device
            self._pipeline = pipeline("token-classification", **kwargs)
        return self._pipeline

    def _label(self, item: Dict[str, Any]) -> str:
        label = str(item.get("entity_group") or item.get("entity") or "")
        if len(label) > 2 and label[1] == "-" and label[0] in "BIESL":
            label = label[2:]
        return label.upper()

    @staticmethod
    def _expand(text: str, start: int, end: int) -> Tuple[int, int]:
        # Grow to whole words (subword models can return part of a word) ...
        while start > 0 and text[start - 1].isalnum():
            start -= 1
        while end < len(text) and text[end].isalnum():
            end += 1
        # ... but keep Turkish case suffixes after an apostrophe out.
        piece = text[start:end]
        for i, ch in enumerate(piece):
            if ch in _APOSTROPHES:
                end = start + i
                break
        while end > start and not text[end - 1].isalnum():
            end -= 1
        while start < end and not text[start].isalnum():
            start += 1
        return start, end

    def detect(self, text: str) -> List[Entity]:
        if not text.strip():
            return []
        pipe = self._get_pipeline()
        spans: List[Tuple[int, int, float]] = []
        for offset, chunk in _chunks(text, self.max_chars):
            if not chunk.strip():
                continue
            for item in pipe(chunk):
                if self._label(item) not in self.person_labels:
                    continue
                score = float(item.get("score", 1.0))
                if score < self.min_score:
                    continue
                s, e = self._expand(text, offset + int(item["start"]), offset + int(item["end"]))
                if e > s:
                    spans.append((s, e, score))

        # Merge pieces of one name that the model returned separately.
        spans.sort()
        merged: List[Tuple[int, int, float]] = []
        for s, e, score in spans:
            if merged and s <= merged[-1][1] + 1 and text[merged[-1][1] : s].strip() == "":
                ps, pe, pscore = merged[-1]
                merged[-1] = (ps, max(pe, e), min(pscore, score))
            else:
                merged.append((s, e, score))
        return [Entity(EntityType.PERSON, s, e, text[s:e], score, "ner") for s, e, score in merged]


class CombinedNameDetector:
    """Union of several name detectors (overlaps are resolved later)."""

    entity_type = EntityType.PERSON

    def __init__(self, *detectors: Any) -> None:
        self.detectors = detectors

    def detect(self, text: str) -> List[Entity]:
        out: List[Entity] = []
        for det in self.detectors:
            out.extend(det.detect(text))
        return out


_NER_CACHE: dict[Tuple[str, Any], TransformersNameDetector] = {}

NameMode = Union[str, bool, None, Any]


def build_name_detector(mode: NameMode = "auto", *, model: Optional[str] = None, device: Any = None) -> Any:
    """Create a name detector.

    ``mode`` can be:

    * ``"auto"`` (default): the NER model if ``transformers`` is installed,
      otherwise the gazetteer.
    * ``"ner"``: always the NER model (raises if not installed).
    * ``"gazetteer"``: always the gazetteer.
    * ``"both"``: NER and gazetteer together (best recall).
    * ``"off"``, ``False`` or ``None``: no name detection.
    * any object with a ``detect(text)`` method: used as is.

    NER detectors are cached per model, so creating many anonymizers does not
    load the model again.
    """
    if mode is None or mode is False:
        return None
    if not isinstance(mode, str):
        if hasattr(mode, "detect"):
            return mode
        raise TypeError("names must be a mode string or an object with a detect(text) method")

    key = mode.strip().lower()
    if key in {"off", "none", "no", "false"}:
        return None
    if key == "gazetteer":
        return GazetteerNameDetector()

    def ner() -> TransformersNameDetector:
        cache_key = (model or DEFAULT_NER_MODEL, device)
        if cache_key not in _NER_CACHE:
            _NER_CACHE[cache_key] = TransformersNameDetector(model or DEFAULT_NER_MODEL, device=device)
        return _NER_CACHE[cache_key]

    if key == "ner":
        if not transformers_available():
            raise MissingDependencyError(
                'names="ner" needs transformers and torch. Install them with: pip install "turkpii[ner]"'
            )
        return ner()
    if key == "both":
        if not transformers_available():
            raise MissingDependencyError(
                'names="both" needs transformers and torch. Install them with: pip install "turkpii[ner]"'
            )
        return CombinedNameDetector(ner(), GazetteerNameDetector())
    if key == "auto":
        return ner() if transformers_available() else GazetteerNameDetector()
    raise ValueError(f"Unknown names mode {mode!r}. Use auto, ner, gazetteer, both or off.")
