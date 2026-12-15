"""Values that look like personal data but should stay in the text.

Typical use: an institution's public contact details (``info@example.edu.tr``,
the switchboard number) that a chatbot is allowed to show.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, FrozenSet, Iterable, Mapping, Optional, Union

from ._text import digits_only
from .entities import Entity, EntityType
from .masking import normalize_value
from .validators import normalize_tr_phone


def _phone_key(value: str) -> Optional[str]:
    national = normalize_tr_phone(value)
    if national is not None:
        return national
    digits = digits_only(value)
    return digits[-10:] if len(digits) >= 10 else None


@dataclass(frozen=True)
class Allowlist:
    """Values that are never masked.

    * ``emails``: exact addresses (case-insensitive).
    * ``domains``: every address at this domain or its subdomains, so
      ``"example.edu.tr"`` also covers ``bim.example.edu.tr``.
    * ``phones``: numbers in any format; ``0212 000 00 00`` also covers
      ``+90 (212) 000-00-00``.
    * ``values``: anything else, matched after normalisation (names are
      compared case-insensitively with Turkish rules, numbers by their digits).

    >>> allow = Allowlist(domains=["example.edu.tr"], phones=["0212 000 00 00"])
    >>> allow.allows(Entity(EntityType.EMAIL, 0, 20, "bilgi@example.edu.tr"))
    True
    """

    emails: FrozenSet[str] = field(default_factory=frozenset)
    domains: FrozenSet[str] = field(default_factory=frozenset)
    phones: FrozenSet[str] = field(default_factory=frozenset)
    values: FrozenSet[str] = field(default_factory=frozenset)

    def __init__(
        self,
        *,
        emails: Iterable[str] = (),
        domains: Iterable[str] = (),
        phones: Iterable[str] = (),
        values: Iterable[str] = (),
    ) -> None:
        object.__setattr__(self, "emails", frozenset(e.strip().lower() for e in emails if e.strip()))
        object.__setattr__(
            self, "domains", frozenset(d.strip().lower().lstrip("@").rstrip(".") for d in domains if d.strip())
        )
        phone_keys = {_phone_key(p) for p in phones}
        object.__setattr__(self, "phones", frozenset(k for k in phone_keys if k))
        object.__setattr__(self, "values", frozenset(v for v in values if v.strip()))
        object.__setattr__(self, "_normalized", None)

    @classmethod
    def from_mapping(cls, data: Mapping[str, Iterable[str]]) -> Allowlist:
        """Build from a dict such as one loaded from JSON or a database."""
        unknown = set(data) - {"emails", "domains", "phones", "values"}
        if unknown:
            raise ValueError(f"Unknown allowlist keys: {sorted(unknown)}")
        return cls(**{k: list(v) for k, v in data.items()})

    def __bool__(self) -> bool:
        return bool(self.emails or self.domains or self.phones or self.values)

    def _normalized_values(self) -> FrozenSet[str]:
        cached: Optional[FrozenSet[str]] = getattr(self, "_normalized", None)
        if cached is None:
            keys = set()
            for value in self.values:
                for etype in EntityType:
                    keys.add(normalize_value(Entity(etype, 0, len(value), value)))
            cached = frozenset(k for k in keys if k)
            object.__setattr__(self, "_normalized", cached)
        return cached

    def allows(self, entity: Entity) -> bool:
        """``True`` when ``entity`` should be left in the text."""
        if entity.type is EntityType.EMAIL:
            address = entity.text.strip().lower()
            if address in self.emails:
                return True
            domain = address.rsplit("@", 1)[-1]
            if any(domain == d or domain.endswith("." + d) for d in self.domains):
                return True
        if entity.type is EntityType.PHONE and self.phones:
            key = _phone_key(entity.text)
            if key is not None and key in self.phones:
                return True
        if self.values:
            return normalize_value(entity) in self._normalized_values()
        return False


AllowlistLike = Union[Allowlist, Mapping[str, Iterable[str]], None]


def as_allowlist(value: Any) -> Optional[Allowlist]:
    """Accept an :class:`Allowlist`, a dict with the same keys, or ``None``."""
    if value is None or isinstance(value, Allowlist):
        return value or None
    if isinstance(value, Mapping):
        return Allowlist.from_mapping(value) or None
    raise TypeError("allowlist must be an Allowlist, a dict or None")
