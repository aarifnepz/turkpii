"""The detector interface."""

from __future__ import annotations

import re
from typing import Callable, List, Optional, Protocol, runtime_checkable

from ..entities import Entity, EntityType


@runtime_checkable
class Detector(Protocol):
    """Anything with an ``entity_type`` and a ``detect(text)`` method.

    You can pass your own detectors to :class:`turkpii.Anonymizer` as long as
    they follow this protocol.
    """

    entity_type: EntityType

    def detect(self, text: str) -> List[Entity]: ...


class RegexDetector:
    """A detector built from a regular expression and an optional validator.

    ``validator`` receives the matched string and returns ``True`` when the
    match is real. When ``validate`` is ``False`` every regex match is kept.
    """

    entity_type: EntityType

    def __init__(
        self,
        entity_type: EntityType,
        pattern: re.Pattern[str],
        validator: Optional[Callable[[str], bool]] = None,
        *,
        validate: bool = True,
        group: int = 0,
    ) -> None:
        self.entity_type = entity_type
        self.pattern = pattern
        self.validator = validator
        self.validate = validate
        self.group = group

    def detect(self, text: str) -> List[Entity]:
        found: List[Entity] = []
        for match in self.pattern.finditer(text):
            value = match.group(self.group)
            if self.validate and self.validator is not None and not self.validator(value):
                continue
            start, end = match.span(self.group)
            found.append(Entity(self.entity_type, start, end, value))
        return found

    def __repr__(self) -> str:  # pragma: no cover - trivial
        return f"{type(self).__name__}(validate={self.validate})"
