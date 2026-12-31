"""turkpii: find and mask personal data in Turkish text.

Quick start::

    >>> from turkpii import anonymize
    >>> anonymize("IBAN: TR05 0009 9000 0000 0000 0000 01", names="off")
    'IBAN: [IBAN]'
"""

from .allowlist import Allowlist
from .anonymizer import AnonymizationResult, Anonymizer, anonymize, deanonymize, detect
from .detectors.base import Detector, RegexDetector
from .detectors.names import (
    DEFAULT_NER_MODEL,
    GazetteerNameDetector,
    MissingDependencyError,
    TransformersNameDetector,
    transformers_available,
)
from .detectors.structured import EmailDetector, IBANDetector, PhoneDetector, TCKNDetector
from .entities import Entity, EntityType
from .masking import MaskStyle
from .validators import (
    is_plausible_tckn,
    is_valid_iban,
    is_valid_tckn,
    is_valid_tr_iban,
    is_valid_tr_phone,
    tr_phone_kind,
)

__version__ = "0.1.1"

__all__ = [
    "DEFAULT_NER_MODEL",
    "Allowlist",
    "AnonymizationResult",
    "Anonymizer",
    "Detector",
    "EmailDetector",
    "Entity",
    "EntityType",
    "GazetteerNameDetector",
    "IBANDetector",
    "MaskStyle",
    "MissingDependencyError",
    "PhoneDetector",
    "RegexDetector",
    "TCKNDetector",
    "TransformersNameDetector",
    "__version__",
    "anonymize",
    "deanonymize",
    "detect",
    "is_plausible_tckn",
    "is_valid_iban",
    "is_valid_tckn",
    "is_valid_tr_iban",
    "is_valid_tr_phone",
    "tr_phone_kind",
    "transformers_available",
]
