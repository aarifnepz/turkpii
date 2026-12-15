"""Detectors that find each kind of personal data."""

from .base import Detector, RegexDetector
from .names import (
    CombinedNameDetector,
    GazetteerNameDetector,
    TransformersNameDetector,
    build_name_detector,
)
from .structured import EmailDetector, IBANDetector, PhoneDetector, TCKNDetector

__all__ = [
    "CombinedNameDetector",
    "Detector",
    "EmailDetector",
    "GazetteerNameDetector",
    "IBANDetector",
    "PhoneDetector",
    "RegexDetector",
    "TCKNDetector",
    "TransformersNameDetector",
    "build_name_detector",
]
