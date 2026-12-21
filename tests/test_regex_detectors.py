"""Unit tests for the pattern detectors. All values are synthetic."""

import pytest

from indiapii_shield.detectors import detect_all
from indiapii_shield.detectors.checksums import verhoeff_check_digit
from indiapii_shield.spans import EntityType, Span

# A checksum-valid synthetic 12-digit number, and the same number with the
# last digit changed (so it fails the checksum).
_BODY = "23456789012"
VALID_AADHAAR = _BODY + verhoeff_check_digit(_BODY)  # 234567890128
INVALID_AADHAAR = _BODY + str((int(VALID_AADHAAR[-1]) + 1) % 10)


def found(text: str, entity: EntityType) -> list[str]:
    return [s.text for s in detect_all(text) if s.entity_type == entity]


# --- Aadhaar --------------------------------------------------------------

@pytest.mark.parametrize(
    "written",
    [
        VALID_AADHAAR,
        f"{VALID_AADHAAR[:4]} {VALID_AADHAAR[4:8]} {VALID_AADHAAR[8:]}",
        f"{VALID_AADHAAR[:4]}-{VALID_AADHAAR[4:8]}-{VALID_AADHAAR[8:]}",
    ],
)
def test_aadhaar_formats_detected(written):
    assert found(f"My Aadhaar is {written}.", EntityType.AADHAAR) == [written]


def test_aadhaar_checksum_failure_rejected():
    assert found(f"Order ref {INVALID_AADHAAR}", EntityType.AADHAAR) == []


def test_aadhaar_mixed_separators_rejected():
    mixed = f"{VALID_AADHAAR[:4]} {VALID_AADHAAR[4:8]}-{VALID_AADHAAR[8:]}"
    assert found(mixed, EntityType.AADHAAR) == []


def test_aadhaar_not_matched_inside_longer_number():
    assert found("9" + VALID_AADHAAR + "9", EntityType.AADHAAR) == []


def test_aadhaar_starting_with_0_or_1_rejected():
    for first in "01":
        body = first + "3456789012"
        assert found(body + verhoeff_check_digit(body), EntityType.AADHAAR) == []


# --- PAN ------------------------------------------------------------------

def test_pan_detected_with_case_based_score():
    upper = [s for s in detect_all("PAN: ABCPK1234F") if s.entity_type == EntityType.PAN]
    lower = [s for s in detect_all("pan: abcpk1234f") if s.entity_type == EntityType.PAN]
    assert [s.text for s in upper] == ["ABCPK1234F"] and upper[0].score == 0.9
    assert [s.text for s in lower] == ["abcpk1234f"] and lower[0].score == 0.7


def test_pan_invalid_holder_type_rejected():
    assert found("ABCXK1234F", EntityType.PAN) == []  # X is not a holder type


def test_pan_not_matched_inside_word():
    assert found("XABCPK1234F", EntityType.PAN) == []


# --- Phone ----------------------------------------------------------------

@pytest.mark.parametrize(
    "written",
    ["9876543210", "98765 43210", "98765-43210", "+91 98765 43210",
     "+919876543210", "+91-9876543210", "09876543210", "0091 9876543210",
     "987 654 3210", "+91 987-654-3210"],
)
def test_phone_formats_detected(written):
    assert found(f"call {written} today", EntityType.PHONE) == [written]


@pytest.mark.parametrize("not_phone", ["5876543210", "987654321", "98765432101"])
def test_phone_wrong_start_or_length_rejected(not_phone):
    assert found(not_phone, EntityType.PHONE) == []


# --- UPI and email --------------------------------------------------------

def test_upi_known_handle_high_score_and_trailing_full_stop():
    spans = [s for s in detect_all("Pay me at priya.s@okaxis.") if s.entity_type == EntityType.UPI]
    assert [s.text for s in spans] == ["priya.s@okaxis"]
    assert spans[0].score == 0.9


def test_upi_unknown_handle_low_score():
    spans = [s for s in detect_all("meet at office@home") if s.entity_type == EntityType.UPI]
    assert [s.score for s in spans] == [0.5]


def test_email_is_not_also_flagged_as_upi():
    text = "write to priya.sharma@example.com."
    assert found(text, EntityType.EMAIL) == ["priya.sharma@example.com"]
    assert found(text, EntityType.UPI) == []


def test_email_with_subdomain_and_plus():
    assert found("x.y+test@mail.example.co.in", EntityType.EMAIL) == ["x.y+test@mail.example.co.in"]


# --- IFSC -----------------------------------------------------------------

def test_ifsc_detected():
    assert found("IFSC SBIN0001234 Pune branch", EntityType.IFSC) == ["SBIN0001234"]


def test_ifsc_fifth_char_must_be_zero():
    assert found("SBIN1001234", EntityType.IFSC) == []


# --- PIN code -------------------------------------------------------------

@pytest.mark.parametrize("written", ["411001", "411 001"])
def test_pin_detected(written):
    assert found(f"Pune {written}", EntityType.PIN_CODE) == [written]


@pytest.mark.parametrize("text", ["011001", "4110012", "4,11,001", "Rs 1.411001"])
def test_pin_rejects_bad_start_long_numbers_and_amounts(text):
    assert found(text, EntityType.PIN_CODE) == []


def test_pin_not_flagged_inside_spaced_phone():
    assert found("Call +91 987 654 3210", EntityType.PIN_CODE) == []
    assert found("ref 12 411001", EntityType.PIN_CODE) == []


def test_aadhaar_known_false_positive_on_lucky_checksum():
    # Documented limitation: about 1 in 10 random 12-digit numbers pass
    # Verhoeff. This roll number happens to be one of them.
    assert found("Roll no 2023 1234 5678", EntityType.AADHAAR) == ["2023 1234 5678"]


def test_phone_and_aadhaar_can_overlap():
    # Documented limitation: "91" + a mobile number is also 12 digits; if it
    # also passes Verhoeff, both detectors fire. Step 4 resolves overlaps.
    body = "91987654321"
    number = body + verhoeff_check_digit(body)
    types = {s.entity_type for s in detect_all(number)}
    assert types == {EntityType.AADHAAR, EntityType.PHONE}


def test_pin_known_false_positive_on_otp():
    # Documented limitation: a 6-digit OTP looks exactly like a PIN code.
    # Context rules in step 4 should fix this; for now it is flagged.
    assert found("Your OTP is 482913", EntityType.PIN_CODE) == ["482913"]


# --- Whole pipeline -------------------------------------------------------

def test_overview_example_end_to_end():
    text = (
        "Hi, I'm Priya Sharma from Pune. My Aadhaar is 2345 6789 0128 and my "
        "phone is +91 98765 43210. My bank refund of ₹4,500 is 3 weeks late. "
        f"Order ref {INVALID_AADHAAR}. Please write a short complaint. Pay me at "
        "priya.s@okaxis."
    )
    got = {(s.entity_type, s.text) for s in detect_all(text)}
    assert got == {
        (EntityType.AADHAAR, "2345 6789 0128"),
        (EntityType.PHONE, "+91 98765 43210"),
        (EntityType.UPI, "priya.s@okaxis"),
    }


def test_spans_point_at_the_right_text_and_are_sorted():
    text = "a@b.co then 9876543210 then ABCPK1234F"
    spans = detect_all(text)
    assert all(text[s.start:s.end] == s.text for s in spans)
    assert [s.start for s in spans] == sorted(s.start for s in spans)


def test_no_pii_no_spans():
    assert detect_all("The meeting is at 3 pm in room 12. Bring 2 copies.") == []


def test_span_validates_itself():
    with pytest.raises(ValueError):
        Span(5, 5, EntityType.PAN, "", 0.9, "x")
    with pytest.raises(ValueError):
        Span(0, 3, EntityType.PAN, "abc", 1.5, "x")
