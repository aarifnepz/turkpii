"""Entity types and the :class:`Entity` record returned by detectors."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Iterable, Union


class EntityType(str, Enum):
    """The kinds of personal data turkpii can find."""

    PERSON = "PERSON"
    TCKN = "TCKN"
    PHONE = "PHONE"
    EMAIL = "EMAIL"
    IBAN = "IBAN"

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.value

    @classmethod
    def parse(cls, value: Union[str, EntityType]) -> EntityType:
        """Turn ``"phone"``, ``"PHONE"`` or ``EntityType.PHONE`` into an :class:`EntityType`."""
        if isinstance(value, EntityType):
            return value
        key = str(value).strip().upper()
        aliases = {
            "NAME": "PERSON",
            "AD": "PERSON",
            "PER": "PERSON",
            "TC": "TCKN",
            "TCKIMLIK": "TCKN",
            "TELEFON": "PHONE",
            "TEL": "PHONE",
            "EPOSTA": "EMAIL",
            "E-POSTA": "EMAIL",
            "MAIL": "EMAIL",
        }
        key = aliases.get(key, key)
        try:
            return cls(key)
        except ValueError:
            valid = ", ".join(t.value for t in cls)
            raise ValueError(f"Unknown entity type {value!r}. Valid types: {valid}") from None


#: Higher wins when two detections overlap.
PRIORITY = {
    EntityType.IBAN: 50,
    EntityType.EMAIL: 40,
    EntityType.TCKN: 30,
    EntityType.PHONE: 20,
    EntityType.PERSON: 10,
}


@dataclass(frozen=True)
class Entity:
    """One piece of personal data found in a text.

    ``start`` and ``end`` are character offsets into the original text, so
    ``text[entity.start:entity.end] == entity.text``.
    """

    type: EntityType
    start: int
    end: int
    text: str
    score: float = 1.0
    source: str = "regex"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["type"] = self.type.value
        return data


def parse_types(values: Iterable[Union[str, EntityType]] | None) -> frozenset[EntityType]:
    """Parse a list of entity type names; ``None`` means all types."""
    if values is None:
        return frozenset(EntityType)
    return frozenset(EntityType.parse(v) for v in values)


def resolve_overlaps(entities: Iterable[Entity]) -> list[Entity]:
    """Drop overlapping detections, keeping the most specific one.

    Structured types (IBAN, e-mail, TCKN, phone) win over names; within the
    same type the longer match wins. The result is sorted by ``start``.
    """
    ranked = sorted(
        entities,
        key=lambda e: (-PRIORITY[e.type], -(e.end - e.start), -e.score, e.start),
    )
    kept: list[Entity] = []
    for ent in ranked:
        if all(ent.end <= k.start or ent.start >= k.end for k in kept):
            kept.append(ent)
    return sorted(kept, key=lambda e: e.start)
