"""How detected entities are replaced in the output text."""

from __future__ import annotations

import hashlib
import hmac
import os
from enum import Enum
from typing import Callable, Dict, Mapping, Optional, Union

from ._text import digits_only, join_accents, tr_lower
from .entities import Entity, EntityType


class MaskStyle(str, Enum):
    """Built-in replacement styles.

    ========== ==================================== =====================
    style      example output                       reversible with map
    ========== ==================================== =====================
    tag        ``[AD]``, ``[TCKN]``                 no
    pseudonym  ``[AD_1]``, ``[AD_2]`` (consistent)  yes
    hash       ``[AD_5f2c9a1e]`` (keyed HMAC)       yes
    redact     ``***** ******`` (keeps separators)  no
    partial    ``*********46``, ``A*** Y*****``     no
    ========== ==================================== =====================
    """

    TAG = "tag"
    PSEUDONYM = "pseudonym"
    HASH = "hash"
    REDACT = "redact"
    PARTIAL = "partial"


LABELS: Dict[str, Dict[EntityType, str]] = {
    "tr": {
        EntityType.PERSON: "AD",
        EntityType.TCKN: "TCKN",
        EntityType.PHONE: "TELEFON",
        EntityType.EMAIL: "EPOSTA",
        EntityType.IBAN: "IBAN",
    },
    "en": {
        EntityType.PERSON: "NAME",
        EntityType.TCKN: "TCKN",
        EntityType.PHONE: "PHONE",
        EntityType.EMAIL: "EMAIL",
        EntityType.IBAN: "IBAN",
    },
}

#: A custom style: called with the entity and returns the replacement.
CustomStyle = Callable[[Entity], str]


def resolve_labels(labels: Union[str, Mapping[Union[str, EntityType], str]]) -> Dict[EntityType, str]:
    """Turn ``"tr"``, ``"en"`` or a partial mapping into a full label table."""
    if isinstance(labels, str):
        try:
            return dict(LABELS[labels.lower()])
        except KeyError:
            raise ValueError(f"Unknown label set {labels!r}. Use 'tr', 'en' or a dict.") from None
    table = dict(LABELS["tr"])
    for key, value in labels.items():
        table[EntityType.parse(key)] = value
    return table


def normalize_value(entity: Entity) -> str:
    """Canonical form used so that the same value always gets the same pseudonym."""
    if entity.type in (EntityType.TCKN, EntityType.PHONE):
        digits = digits_only(entity.text)
        if entity.type is EntityType.PHONE and len(digits) > 10:
            digits = digits[-10:]
        return digits
    if entity.type is EntityType.IBAN:
        return "".join(ch for ch in entity.text if ch.isalnum()).upper()
    if entity.type is EntityType.EMAIL:
        return join_accents(entity.text).lower()
    return " ".join(tr_lower(join_accents(entity.text)).split())


def _redact(text: str, mask_char: str) -> str:
    return "".join(mask_char if ch.isalnum() else ch for ch in join_accents(text))


def _partial(entity: Entity, mask_char: str) -> str:
    text = join_accents(entity.text)
    if entity.type is EntityType.EMAIL:
        local, _, domain = text.partition("@")
        return local[:1] + mask_char * max(len(local) - 1, 1) + "@" + domain
    if entity.type is EntityType.PERSON:
        return " ".join(w[:1] + mask_char * (len(w) - 1) for w in text.split())
    keep = 4 if entity.type is EntityType.IBAN else 2
    # Keep the last `keep` digits (and the TR prefix of an IBAN), mask the rest.
    total = sum(ch.isdigit() for ch in text)
    out = []
    seen = 0
    for ch in text:
        if ch.isdigit():
            seen += 1
            out.append(ch if seen > total - keep else mask_char)
        else:
            out.append(ch)
    return "".join(out)


class Masker:
    """Produces replacements and remembers pseudonyms between calls."""

    def __init__(
        self,
        style: Union[str, MaskStyle, CustomStyle] = MaskStyle.TAG,
        *,
        labels: Union[str, Mapping[Union[str, EntityType], str]] = "tr",
        salt: Union[str, bytes, None] = None,
        mask_char: str = "*",
        hash_length: int = 8,
    ) -> None:
        if callable(style) and not isinstance(style, (str, MaskStyle)):
            self.style: Union[MaskStyle, CustomStyle] = style
        else:
            try:
                self.style = MaskStyle(str(style.value if isinstance(style, MaskStyle) else style).lower())
            except ValueError:
                valid = ", ".join(s.value for s in MaskStyle)
                raise ValueError(f"Unknown style {style!r}. Use one of: {valid}, or a callable.") from None
        if len(mask_char) != 1:
            raise ValueError("mask_char must be a single character")
        self.labels = resolve_labels(labels)
        if salt is None:
            salt = os.urandom(32)
        self._key = salt.encode("utf-8") if isinstance(salt, str) else salt
        self.mask_char = mask_char
        self.hash_length = hash_length
        self._pseudonyms: Dict[EntityType, Dict[str, str]] = {}
        self._counters: Dict[EntityType, int] = {}

    def reset(self) -> None:
        """Forget pseudonyms, so numbering starts at 1 again."""
        self._pseudonyms.clear()
        self._counters.clear()

    @property
    def reversible(self) -> bool:
        return self.style in (MaskStyle.PSEUDONYM, MaskStyle.HASH)

    def replacement(self, entity: Entity) -> str:
        style = self.style
        if not isinstance(style, MaskStyle):
            return style(entity)
        label = self.labels[entity.type]
        if style is MaskStyle.TAG:
            return f"[{label}]"
        if style is MaskStyle.REDACT:
            return _redact(entity.text, self.mask_char)
        if style is MaskStyle.PARTIAL:
            return _partial(entity, self.mask_char)
        key = normalize_value(entity)
        if style is MaskStyle.HASH:
            digest = hmac.new(self._key, f"{entity.type.value}:{key}".encode(), hashlib.sha256)
            return f"[{label}_{digest.hexdigest()[: self.hash_length]}]"
        # pseudonym
        table = self._pseudonyms.setdefault(entity.type, {})
        if key not in table:
            self._counters[entity.type] = self._counters.get(entity.type, 0) + 1
            table[key] = f"[{label}_{self._counters[entity.type]}]"
        return table[key]

    def existing(self, entity: Entity) -> Optional[str]:  # pragma: no cover - helper
        return self._pseudonyms.get(entity.type, {}).get(normalize_value(entity))
