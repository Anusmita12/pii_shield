"""NER smoke tests. They load a real spaCy model (a few seconds, once)."""

import pytest

from indiapii_shield.detectors import detect
from indiapii_shield.detectors.ner import NerDetector
from indiapii_shield.spans import EntityType


@pytest.fixture(scope="module")
def ner():
    return NerDetector("en_core_web_lg")


def test_finds_a_clear_person_name(ner):
    spans = ner.detect("Hi, I'm Priya Sharma and I need help with my refund.")
    assert ("PERSON", "Priya Sharma") in [(s.entity_type.value, s.text) for s in spans]


def test_only_person_and_location_types(ner):
    spans = ner.detect("Priya Sharma from Mumbai paid Infosys ₹4,500 on Monday.")
    assert {s.entity_type for s in spans} <= {EntityType.PERSON, EntityType.LOCATION}


def test_offsets_match_text(ner):
    text = "Rent agreement between Gagan Sami and Azad Balan in Delhi."
    for s in ner.detect(text):
        assert text[s.start:s.end] == s.text


def test_full_pipeline_combines_regex_and_ner():
    text = "Hi, I'm Priya Sharma. My Aadhaar is 2345 6789 0128. OTP 482913."
    got = {(s.entity_type.value, s.text) for s in detect(text)}
    assert ("PERSON", "Priya Sharma") in got
    assert ("AADHAAR", "2345 6789 0128") in got
    assert not any(t == "PIN_CODE" for t, _ in got)  # the OTP is dropped


def test_known_weakness_lowercase_names():
    # Documented limitation: the model relies heavily on capital letters.
    spans = NerDetector("en_core_web_lg").detect("i am wridesh chana from nashik")
    assert ("PERSON", "wridesh chana") not in [(s.entity_type.value, s.text) for s in spans]
