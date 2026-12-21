"""The shared result type: a detected piece of PII inside a text."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class EntityType(str, Enum):
    AADHAAR = "AADHAAR"
    PAN = "PAN"
    PHONE = "PHONE"
    UPI = "UPI"
    IFSC = "IFSC"
    EMAIL = "EMAIL"
    PIN_CODE = "PIN_CODE"
    # Labelled in the synthetic dataset from step 3; detected from step 4 (NER).
    PERSON = "PERSON"
    LOCATION = "LOCATION"


@dataclass(frozen=True)
class Span:
    """A detected entity: text[start:end] == self.text."""

    start: int
    end: int
    entity_type: EntityType
    text: str
    score: float  # heuristic confidence in [0, 1], not a calibrated probability
    source: str  # name of the detector that produced it

    def __post_init__(self) -> None:
        if not 0 <= self.start < self.end:
            raise ValueError(f"invalid span offsets: {self.start}..{self.end}")
        if not 0.0 <= self.score <= 1.0:
            raise ValueError(f"score must be in [0, 1], got {self.score}")
