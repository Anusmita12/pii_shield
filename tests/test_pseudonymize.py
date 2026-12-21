"""Masking and restoring. All values are synthetic."""

import pytest

from indiapii_shield.pseudonymize import PLACEHOLDER_RE, Vault, normalize
from indiapii_shield.spans import EntityType, Span

P, L, PH, A = EntityType.PERSON, EntityType.LOCATION, EntityType.PHONE, EntityType.AADHAAR


def spans_for(text: str, *items: tuple[EntityType, str]) -> list[Span]:
    """Build spans by finding each value's first occurrence after the previous one."""
    out, pos = [], 0
    for etype, value in items:
        start = text.index(value, pos)
        out.append(Span(start, start + len(value), etype, value, 0.9, "test"))
        pos = start + len(value)
    return out


TEXT = "Priya Sharma from Pune paid Ravi Kumar. Priya Sharma called +91 98765 43210."
SPANS = spans_for(TEXT, (P, "Priya Sharma"), (L, "Pune"), (P, "Ravi Kumar"), (P, "Priya Sharma"),
                  (PH, "+91 98765 43210"))


# --- masking --------------------------------------------------------------

def test_mask_uses_consistent_numbered_placeholders():
    v = Vault()
    assert v.mask(TEXT, SPANS) == (
        "[PERSON_1] from [LOCATION_1] paid [PERSON_2]. [PERSON_1] called [PHONE_1]."
    )
    assert len(v) == 4


def test_same_value_different_spelling_same_placeholder_across_messages():
    v = Vault()
    v.mask(TEXT, SPANS)
    t2 = "Call 9876543210 or PRIYA  SHARMA."
    masked = v.mask(t2, spans_for(t2, (PH, "9876543210"), (P, "PRIYA  SHARMA")))
    assert masked == "Call [PHONE_1] or [PERSON_1]."


def test_mask_rejects_overlapping_or_wrong_spans():
    v = Vault()
    with pytest.raises(ValueError, match="overlapping"):
        v.mask("abcdef", [Span(0, 4, P, "abcd", 0.9, "t"), Span(2, 6, L, "cdef", 0.9, "t")])
    with pytest.raises(ValueError, match="does not match"):
        v.mask("abcdef", [Span(0, 3, P, "xyz", 0.9, "t")])


def test_no_spans_text_unchanged():
    assert Vault().mask("nothing personal here", []) == "nothing personal here"


def test_repr_never_shows_real_values():
    v = Vault()
    v.mask(TEXT, SPANS)
    assert "Priya" not in repr(v) and "98765" not in repr(v)


def test_placeholder_typed_by_user_is_not_reused_or_restored():
    v = Vault()
    text = "Template uses [PERSON_1]. Real name: Asha Rao."
    masked = v.mask(text, spans_for(text, (P, "Asha Rao")))
    assert masked == "Template uses [PERSON_1]. Real name: [PERSON_2]."
    r = v.restore(masked)
    assert r.text == text
    assert r.unknown == ["[PERSON_1]"]


# --- restoring ------------------------------------------------------------

def test_round_trip_restores_original():
    v = Vault()
    assert v.restore(v.mask(TEXT, SPANS)).text == TEXT


@pytest.mark.parametrize(
    "variant",
    ["[PERSON_1]", "[PERSON 1]", "[person_1]", "[Person-1]", "{PERSON_1}", "<PERSON_1>",
     "[[PERSON_1]]", "(PERSON_1)", "PERSON_1", "person_1", "[ PERSON_1 ]"],
)
def test_restore_accepts_common_mangled_variants(variant):
    v = Vault()
    v.mask(TEXT, SPANS)
    r = v.restore(f"Dear {variant}, thanks.")
    assert r.text == "Dear Priya Sharma, thanks."
    assert r.restored == 1
    assert r.variants_fixed == (0 if variant == "[PERSON_1]" else 1)


def test_restore_handles_multiword_type_and_possessive():
    v = Vault()
    text = "Deliver to 411001 for Asha Rao."
    v.mask(text, spans_for(text, (EntityType.PIN_CODE, "411001"), (P, "Asha Rao")))
    r = v.restore("[PIN CODE 1] is [PERSON_1]'s PIN.")
    assert r.text == "411001 is Asha Rao's PIN."


@pytest.mark.parametrize("wrapped", ["(Aadhaar [AADHAAR_1])", "[see {AADHAAR_1}]", "<b>[AADHAAR_1]</b>"])
def test_surrounding_brackets_are_not_swallowed(wrapped):
    # Regression: "[AADHAAR_1])" used to consume the sentence's own ")".
    v = Vault()
    text = "Aadhaar 2345 6789 0128"
    v.mask(text, spans_for(text, (A, "2345 6789 0128")))
    assert v.restore(wrapped).text == wrapped.replace("[AADHAAR_1]", "2345 6789 0128").replace(
        "{AADHAAR_1}", "2345 6789 0128")


def test_mismatched_brackets_fall_back_to_bare_form():
    # "[PERSON_1)" is not a bracketed placeholder, but its inner "PERSON_1"
    # still matches the bare form: the value is restored, stray brackets stay.
    v = Vault()
    v.mask(TEXT, SPANS)
    assert v.restore("[PERSON_1)").text == "[Priya Sharma)"


def test_unknown_placeholder_left_and_reported():
    v = Vault()
    v.mask(TEXT, SPANS)
    r = v.restore("[PERSON_1] and [PERSON_9] met at [LOCATION_1].")
    assert r.text == "Priya Sharma and [PERSON_9] met at Pune."
    assert r.unknown == ["[PERSON_9]"]


@pytest.mark.parametrize("prose", ["person 1 of 3 arrived", "Room 1 is free", "phone 2 is broken"])
def test_bare_words_without_underscore_are_not_touched(prose):
    v = Vault()
    v.mask(TEXT, SPANS)
    assert v.restore(prose).text == prose


def test_known_limitation_model_paraphrase_is_not_restored():
    # If the model rewrites a placeholder into words, we cannot restore it.
    v = Vault()
    v.mask(TEXT, SPANS)
    r = v.restore("Person one lives in location one.")
    assert r.restored == 0 and r.text == "Person one lives in location one."


def test_clear_forgets_everything():
    v = Vault()
    v.mask(TEXT, SPANS)
    v.clear()
    assert len(v) == 0 and v.restore("[PERSON_1]").text == "[PERSON_1]"


# --- helpers --------------------------------------------------------------

def test_normalize_examples():
    assert normalize(PH, "+91 98765-43210") == normalize(PH, "09876543210") == "9876543210"
    assert normalize(A, "2345 6789 0128") == "234567890128"
    assert normalize(EntityType.PAN, "abcpk 1234 f") == "ABCPK1234F"
    assert normalize(P, "  Priya   SHARMA ") == "priya sharma"


def test_placeholder_regex_finds_all_issued_forms():
    for t in EntityType:
        assert PLACEHOLDER_RE.fullmatch(f"[{t.value}_3]")
