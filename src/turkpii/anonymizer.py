"""The :class:`Anonymizer` and the convenience functions built on it."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Union

from ._text import join_accents_with_offsets
from .allowlist import AllowlistLike, as_allowlist
from .detectors.names import NameMode, build_name_detector
from .detectors.structured import EmailDetector, IBANDetector, PhoneDetector, TCKNDetector
from .entities import Entity, EntityType, parse_types, resolve_overlaps
from .masking import CustomStyle, Masker, MaskStyle

TypeList = Optional[Iterable[Union[str, EntityType]]]


@dataclass
class AnonymizationResult:
    """What :meth:`Anonymizer.anonymize` returns.

    * ``text``: the anonymized text.
    * ``entities``: what was found, with offsets into the *original* text.
    * ``mapping``: placeholder -> original value. Filled for the
      ``pseudonym`` and ``hash`` styles; pass it to :func:`deanonymize` to
      restore the original values (for example after an LLM call).
    """

    text: str
    entities: List[Entity] = field(default_factory=list)
    mapping: Dict[str, str] = field(default_factory=dict)

    def __str__(self) -> str:
        return self.text

    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "entities": [e.to_dict() for e in self.entities],
            "mapping": dict(self.mapping),
        }


class Anonymizer:
    """Find and mask personal data in Turkish text.

    Parameters
    ----------
    entities:
        Which types to look for, e.g. ``["TCKN", "IBAN"]``. Default: all.
    exclude:
        Types to skip, e.g. ``["PERSON"]``.
    style:
        ``"tag"`` (default), ``"pseudonym"``, ``"hash"``, ``"redact"``,
        ``"partial"`` or a callable ``f(entity) -> str``.
    labels:
        ``"tr"`` (``[AD]``, ``[TELEFON]``...), ``"en"`` (``[NAME]``,
        ``[PHONE]``...) or a dict overriding some labels.
    names:
        Name detection mode: ``"auto"``, ``"ner"``, ``"gazetteer"``,
        ``"both"``, ``"off"``, or your own detector object.
    ner_model, device:
        Hugging Face model id and device for the NER backend.
    validate:
        When ``True`` (default) TCKNs, IBANs and phone numbers must pass their
        checksum or area-code checks. Set ``False`` to also mask numbers that
        only look right (useful for typo-ridden data).
    tckn_check:
        ``"checksum"`` (official rules), ``"lenient"`` (first digit not 0,
        last digit even, so typos are masked too) or ``"none"``. Default:
        ``"checksum"``, or ``"none"`` when ``validate=False``.
    phone_kinds:
        Which phone numbers to mask: any of ``"mobile"``, ``"landline"``,
        ``"special"`` (850/800). Default: all.
    allowlist:
        Values to leave in the text, such as public contact details. An
        :class:`turkpii.Allowlist` or a dict with ``emails``, ``domains``,
        ``phones`` and ``values`` lists.
    salt:
        Secret key for the ``hash`` style. Without it a random key is created
        per instance, so hashes are not stable across runs.
    detectors:
        Extra detectors (objects with ``entity_type`` and ``detect(text)``).

    The same instance keeps pseudonyms between calls, so ``[AD_1]`` stays the
    same person across a whole conversation. Call :meth:`reset` to start over.
    """

    def __init__(
        self,
        *,
        entities: TypeList = None,
        exclude: TypeList = None,
        style: Union[str, MaskStyle, CustomStyle] = MaskStyle.TAG,
        labels: Union[str, Mapping[Union[str, EntityType], str]] = "tr",
        names: NameMode = "auto",
        ner_model: Optional[str] = None,
        device: Any = None,
        validate: bool = True,
        tckn_check: Optional[str] = None,
        phone_kinds: Optional[Iterable[str]] = None,
        allowlist: AllowlistLike = None,
        salt: Union[str, bytes, None] = None,
        mask_char: str = "*",
        detectors: Sequence[Any] = (),
    ) -> None:
        wanted = parse_types(entities)
        if exclude is not None:
            wanted = wanted - parse_types(exclude)
        self.entity_types = wanted
        self.masker = Masker(style, labels=labels, salt=salt, mask_char=mask_char)
        self.allowlist = as_allowlist(allowlist)

        self.detectors: List[Any] = []
        if EntityType.IBAN in wanted:
            self.detectors.append(IBANDetector(validate=validate))
        if EntityType.TCKN in wanted:
            self.detectors.append(TCKNDetector(validate=validate, check=tckn_check))
        if EntityType.PHONE in wanted:
            self.detectors.append(PhoneDetector(validate=validate, kinds=phone_kinds))
        if EntityType.EMAIL in wanted:
            self.detectors.append(EmailDetector(validate=validate))
        if EntityType.PERSON in wanted:
            name_detector = build_name_detector(names, model=ner_model, device=device)
            if name_detector is not None:
                self.detectors.append(name_detector)
        self.detectors.extend(detectors)

    def detect(self, text: str) -> List[Entity]:
        """Return the entities in ``text`` (overlaps resolved, sorted by position).

        Allowlisted values are left out.
        """
        joined, offsets = join_accents_with_offsets(text)
        found: List[Entity] = []
        for det in self.detectors:
            found.extend(det.detect(joined))
        if offsets is not None:
            starts, ends = offsets
            spans = [(e, starts[e.start], ends[e.end]) for e in found]
            found = [replace(e, start=start, end=end, text=text[start:end]) for e, start, end in spans]
        resolved = resolve_overlaps(found)
        if self.allowlist is not None:
            resolved = [e for e in resolved if not self.allowlist.allows(e)]
        return resolved

    def anonymize(self, text: str) -> AnonymizationResult:
        """Mask every entity in ``text``."""
        entities = self.detect(text)
        parts: List[str] = []
        mapping: Dict[str, str] = {}
        pos = 0
        for ent in entities:
            parts.append(text[pos : ent.start])
            replacement = self.masker.replacement(ent)
            parts.append(replacement)
            if self.masker.reversible:
                mapping.setdefault(replacement, ent.text)
            pos = ent.end
        parts.append(text[pos:])
        return AnonymizationResult("".join(parts), entities, mapping)

    __call__ = anonymize

    def reset(self) -> None:
        """Forget pseudonyms collected so far."""
        self.masker.reset()


def anonymize(text: str, **kwargs: Any) -> str:
    """Mask personal data in ``text`` and return the new text.

    Accepts the same keyword arguments as :class:`Anonymizer`. For many texts,
    create one :class:`Anonymizer` and reuse it.

    >>> anonymize("TC: 10000000146, tel: 0532 000 00 00", names="off")
    'TC: [TCKN], tel: [TELEFON]'
    """
    return Anonymizer(**kwargs).anonymize(text).text


def detect(text: str, **kwargs: Any) -> List[Entity]:
    """Return the personal data found in ``text``. Same options as :class:`Anonymizer`."""
    return Anonymizer(**kwargs).detect(text)


def deanonymize(text: str, mapping: Mapping[str, str]) -> str:
    """Put original values back using the ``mapping`` of an :class:`AnonymizationResult`.

    >>> a = Anonymizer(style="pseudonym", names="off")
    >>> r = a.anonymize("Mail: ornek@example.com")
    >>> deanonymize(r.text, r.mapping)
    'Mail: ornek@example.com'
    """
    for placeholder in sorted(mapping, key=len, reverse=True):
        text = text.replace(placeholder, mapping[placeholder])
    return text
