"""Named entity recognition (NER) for people and places, using spaCy.

NER is a small machine learning model that labels words in a sentence, for
example "Priya Sharma" as PERSON and "Pune" as GPE (a city, state or
country). Regex cannot do this, because names have no fixed shape.
"""

from __future__ import annotations

from functools import lru_cache

import spacy
from spacy.language import Language

from indiapii_shield.spans import EntityType, Span

DEFAULT_MODEL = "en_core_web_lg"  # override with INDIAPII_NER_MODEL

# spaCy label -> our entity type. ORG is deliberately NOT mapped: on our data
# spaCy tags words like "Aadhaar", "PAN" and "OTP" as ORG.
LABEL_MAP = {
    "PERSON": EntityType.PERSON,
    "GPE": EntityType.LOCATION,  # cities, states, countries
    "LOC": EntityType.LOCATION,  # other places (rivers, regions)
}

# spaCy's small models give no per-entity probability, so all NER spans get
# the same fixed confidence.
NER_SCORE = 0.7


@lru_cache(maxsize=4)
def load_model(name: str = DEFAULT_MODEL) -> Language:
    """Load once and reuse; only the NER component is needed."""
    return spacy.load(name, disable=["parser", "lemmatizer", "attribute_ruler"])


class NerDetector:
    def __init__(self, model_name: str = DEFAULT_MODEL) -> None:
        self.model_name = model_name
        self.name = f"ner_{model_name}"

    def detect(self, text: str) -> list[Span]:
        doc = load_model(self.model_name)(text)
        spans = []
        for ent in doc.ents:
            etype = LABEL_MAP.get(ent.label_)
            if etype is None:
                continue
            spans.append(
                Span(ent.start_char, ent.end_char, etype, ent.text, NER_SCORE, self.name)
            )
        return spans
