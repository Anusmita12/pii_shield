"""Metrics tested on tiny hand-built examples where the right answer is obvious."""

import pytest

from indiapii_shield.eval.metrics import Counts, coverage, evaluate
from indiapii_shield.spans import EntityType, Span
from indiapii_shield.synth.generator import Example, LabeledSpan

TEXT = "call 9876543210 otp 482913"
#       0    5         15   20    26


def ex_with_phone() -> Example:
    return Example(
        id="t1", template="t", variant="clean", text=TEXT,
        spans=[LabeledSpan(5, 15, "PHONE", "9876543210", "solid")],
        distractors=[LabeledSpan(20, 26, "OTP", "482913")],
    )


def fixed_predictor(*spans):
    return lambda _text: list(spans)


PHONE_EXACT = Span(5, 15, EntityType.PHONE, "9876543210", 0.85, "t")
PHONE_PARTIAL = Span(8, 15, EntityType.PHONE, "6543210", 0.85, "t")
PIN_ON_OTP = Span(20, 26, EntityType.PIN_CODE, "482913", 0.5, "t")


def test_counts_formulas():
    c = Counts(tp=8, fp=2, fn=8)
    assert c.precision == pytest.approx(0.8)
    assert c.recall == pytest.approx(0.5)
    assert c.f1 == pytest.approx(2 * 0.8 * 0.5 / 1.3)


def test_counts_zero_division_is_zero():
    assert Counts().precision == 0.0 and Counts().recall == 0.0 and Counts().f1 == 0.0


def test_exact_hit_plus_distractor_false_positive():
    r = evaluate([ex_with_phone()], fixed_predictor(PHONE_EXACT, PIN_ON_OTP))
    assert (r.counts["PHONE"].tp, r.counts["PHONE"].fp, r.counts["PHONE"].fn) == (1, 0, 0)
    assert (r.counts["PIN_CODE"].tp, r.counts["PIN_CODE"].fp) == (0, 1)
    [err] = r.errors
    assert err.kind == "FP" and err.cause == "distractor:OTP"


def test_partial_span_strict_vs_lenient():
    strict = evaluate([ex_with_phone()], fixed_predictor(PHONE_PARTIAL), mode="strict")
    lenient = evaluate([ex_with_phone()], fixed_predictor(PHONE_PARTIAL), mode="lenient")
    assert (strict.counts["PHONE"].tp, strict.counts["PHONE"].fp, strict.counts["PHONE"].fn) == (0, 1, 1)
    assert {e.cause for e in strict.errors} == {"format:solid", "boundary_mismatch"}
    assert (lenient.counts["PHONE"].tp, lenient.counts["PHONE"].fp, lenient.counts["PHONE"].fn) == (1, 0, 0)


def test_wrong_type_on_right_text_is_fp_and_fn():
    wrong = Span(5, 15, EntityType.AADHAAR, "9876543210", 0.9, "t")
    r = evaluate([ex_with_phone()], fixed_predictor(wrong), mode="lenient")
    assert r.counts["PHONE"].fn == 1 and r.counts["AADHAAR"].fp == 1
    assert any(e.cause == "other_entity:PHONE" for e in r.errors)


def test_duplicate_prediction_counts_once_as_tp_once_as_fp():
    r = evaluate([ex_with_phone()], fixed_predictor(PHONE_EXACT, PHONE_EXACT))
    assert (r.counts["PHONE"].tp, r.counts["PHONE"].fp) == (1, 1)


def test_missed_entity_records_its_format():
    r = evaluate([ex_with_phone()], fixed_predictor())
    [err] = r.errors
    assert err.kind == "FN" and err.cause == "format:solid" and "[[9876543210]]" in err.context


def test_overall_sums_types():
    r = evaluate([ex_with_phone()], fixed_predictor(PHONE_EXACT, PIN_ON_OTP))
    o = r.overall(["PHONE", "PIN_CODE"])
    assert (o.tp, o.fp, o.fn) == (1, 1, 0)


# --- coverage / leak rate -------------------------------------------------


def test_coverage_ignores_type_and_spaces():
    ex = Example(id="c", template="t", variant="clean", text="id 2345 6789",
                 spans=[LabeledSpan(3, 12, "AADHAAR", "2345 6789", "space")])
    # Two predictions of the WRONG type that together cover every digit.
    preds = [Span(3, 7, EntityType.PHONE, "2345", 0.5, "t"), Span(8, 12, EntityType.PIN_CODE, "6789", 0.5, "t")]
    c = coverage([ex], lambda _t: preds)["AADHAAR"]
    assert (c.total, c.full, c.partial, c.leak_rate) == (1, 1, 0, 0.0)


def test_partial_coverage_counts_as_leak():
    c = coverage([ex_with_phone()], fixed_predictor(PHONE_PARTIAL))["PHONE"]
    assert (c.full, c.partial, c.leak_rate) == (0, 1, 1.0)
