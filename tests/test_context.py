"""Context rules and overlap resolution, on hand-made spans (no spaCy needed)."""

import pytest

from indiapii_shield.detectors import detect_all
from indiapii_shield.detectors.context import (
    adjust,
    apply_context,
    clean_ner_span,
    resolve_overlaps,
)
from indiapii_shield.spans import EntityType, Span


def regex_then_context(text: str) -> list[tuple[str, str]]:
    return [(s.entity_type.value, s.text) for s in apply_context(text, detect_all(text))]


# --- PIN codes ------------------------------------------------------------

@pytest.mark.parametrize(
    "text",
    ["Your OTP is 482913", "OTP for login is 482913.", "482913 is your verification code",
     "Monthly rent ₹450000.", "Paid INR 125000 today", "Rs. 450000 received"],
)
def test_codes_and_amounts_are_not_pin_codes(text):
    assert regex_then_context(text) == []


def test_pin_keyword_boosts_score():
    [s] = apply_context("Delivery at Nashik, PIN 422001.", detect_all("Delivery at Nashik, PIN 422001."))
    assert (s.entity_type, s.text, s.score) == (EntityType.PIN_CODE, "422001", 0.95)


def test_pin_without_any_keyword_is_kept_at_low_score():
    [s] = apply_context("Send it to Nashik 422001 please", detect_all("Send it to Nashik 422001 please"))
    assert s.score == 0.5


def test_nearest_keyword_wins():
    text = "Delivery at Nashik, PIN 422001. OTP 482913."
    assert regex_then_context(text) == [("PIN_CODE", "422001")]


# --- Aadhaar-style and phone ----------------------------------------------

def test_order_number_passing_checksum_is_dropped_but_real_aadhaar_kept():
    # Both numbers pass Verhoeff; only the words around them differ.
    assert regex_then_context("Order 2345 6789 0128 shipped") == []
    assert regex_then_context("My Aadhaar is 2345 6789 0128") == [("AADHAAR", "2345 6789 0128")]


def test_keyword_window_is_not_cut_mid_word():
    # "refund" must not be read as the negative word "ref", and "Contact"
    # (more than 20 characters back) must not be cut to "ontact".
    text = "Contact Sai Sinha at +91 84004 74937 or sai820@okicici for the refund of Rs. 450."
    assert ("PHONE", "+91 84004 74937") in regex_then_context(text)


def test_phone_inside_91_prefixed_number_beats_aadhaar_reading():
    # "+91..." is one character longer than the 12-digit Aadhaar reading, so it wins.
    from indiapii_shield.detectors.checksums import verhoeff_check_digit
    body = "91987654321"
    number = body + verhoeff_check_digit(body)
    assert regex_then_context(f"call +{number}") == [("PHONE", "+" + number)]


# --- NER cleanup ----------------------------------------------------------

def ner(text: str, start: int = 0, etype=EntityType.PERSON) -> Span:
    return Span(start, start + len(text), etype, text, 0.7, "ner_test")


def test_ner_span_trimmed_at_line_break():
    s = clean_ner_span(ner("Dalbir Lal\ndalbir_lal49@example.org | +91-"))
    assert s is not None and s.text == "Dalbir Lal" and s.end == len("Dalbir Lal")


@pytest.mark.parametrize("word", ["Aadhaar", "PAN", "OTP", "IFSC", "My Aadhaar", "PAN Card"])
def test_ner_keyword_false_positives_dropped(word):
    assert clean_ner_span(ner(word)) is None


def test_ner_span_starting_with_digit_dropped():
    assert clean_ner_span(ner("9876 Kumar")) is None


def test_normal_ner_span_unchanged():
    s = ner("Priya Sharma")
    assert adjust("Priya Sharma", s) is s


# --- overlaps -------------------------------------------------------------

def test_longer_span_wins_then_higher_score_among_same_source_kind():
    a = Span(0, 10, EntityType.PERSON, "x" * 10, 0.7, "a")
    b = Span(5, 8, EntityType.LOCATION, "xxx", 0.9, "b")
    c = Span(20, 23, EntityType.PIN_CODE, "xxx", 0.5, "c")
    d = Span(20, 23, EntityType.PHONE, "xxx", 0.85, "d")
    assert resolve_overlaps([b, a, c, d]) == [a, d]


def test_touching_spans_do_not_overlap():
    a = Span(0, 5, EntityType.PERSON, "xxxxx", 0.7, "a")
    b = Span(5, 9, EntityType.LOCATION, "xxxx", 0.7, "b")
    assert resolve_overlaps([a, b]) == [a, b]


def test_ner_trim_drops_partial_word():
    s = clean_ner_span(ner("Darika Ganesan via darika_326@okhdfcbank"))
    assert s is not None and s.text == "Darika Ganesan via"


def test_regex_span_beats_longer_overlapping_ner_span():
    upi = Span(19, 40, EntityType.UPI, "darika_326@okhdfcbank", 0.9, "upi_regex")
    long_ner = Span(0, 26, EntityType.PERSON, "Darika Ganesan via darika_", 0.7, "ner_test")
    assert resolve_overlaps([long_ner, upi]) == [upi]
