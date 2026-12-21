"""Pattern detectors: a regex finds candidates, a scorer accepts or rejects them.

Each detector returns Spans. Overlaps between detectors are NOT resolved
here; that is the job of the context rules (step 4).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Optional

from indiapii_shield.detectors.checksums import verhoeff_is_valid
from indiapii_shield.spans import EntityType, Span

# A scorer gets the matched text and returns a confidence, or None to reject.
Scorer = Callable[[str], Optional[float]]


def fixed(score: float) -> Scorer:
    return lambda _text: score


@dataclass(frozen=True)
class RegexDetector:
    name: str
    entity_type: EntityType
    pattern: re.Pattern[str]
    scorer: Scorer

    def detect(self, text: str) -> list[Span]:
        spans = []
        for m in self.pattern.finditer(text):
            score = self.scorer(m.group())
            if score is not None:
                spans.append(
                    Span(m.start(), m.end(), self.entity_type, m.group(), score, self.name)
                )
        return spans


# --- Aadhaar-style number -------------------------------------------------
# 12 digits, first digit 2-9, written as one block or 4-4-4 with the SAME
# separator (space or hyphen) both times (\1 repeats group 1).
AADHAAR_RE = re.compile(r"(?<!\d)[2-9]\d{3}([ -]?)\d{4}\1\d{4}(?!\d)")


def score_aadhaar(text: str) -> Optional[float]:
    digits = re.sub(r"\D", "", text)
    return 0.95 if verhoeff_is_valid(digits) else None


# --- PAN ------------------------------------------------------------------
# AAAAA9999A; the 4th letter is the holder type (P = person, C = company, ...).
PAN_RE = re.compile(r"\b[A-Z]{3}[PCHFATBLJG][A-Z]\d{4}[A-Z]\b", re.IGNORECASE)


def score_pan(text: str) -> Optional[float]:
    # Upper case is how PANs are printed; lower case is more likely a coincidence.
    return 0.9 if text.isupper() else 0.7


# --- Indian mobile number -------------------------------------------------
# Optional +91 / 0091 / 91 / 0 prefix, then 10 digits starting 6-9, written as
# one block, 5-5, or 3-3-4 (with a space or hyphen).
PHONE_RE = re.compile(
    r"(?<![\d+])"
    r"(?:(?:\+|00)?91[ -]?|0)?"
    r"(?:[6-9]\d{4}[ -]?\d{5}|[6-9]\d{2}[ -]\d{3}[ -]\d{4})"
    r"(?!\d)"
)

# --- UPI ID ---------------------------------------------------------------
# name@handle where the handle has no dot (so emails are excluded). A trailing
# full stop is allowed ("pay priya@okaxis."), but ".com" style is not.
UPI_RE = re.compile(
    r"(?<![\w.@-])[A-Za-z0-9._-]{2,256}@[A-Za-z]{2,64}(?![\w@-])(?!\.[A-Za-z0-9])"
)
KNOWN_UPI_HANDLES = frozenset(
    {
        "apl", "axisbank", "axl", "barodampay", "boi", "hdfcbank", "ibl", "icici",
        "idfcbank", "kotak", "okaxis", "okhdfcbank", "okicici", "oksbi", "paytm",
        "pnb", "sbi", "upi", "ybl", "yapl",
    }
)


def score_upi(text: str) -> Optional[float]:
    handle = text.rsplit("@", 1)[1].lower()
    # Unknown handles still count (new banks appear), but with low confidence
    # because "office@home" has the same shape.
    return 0.9 if handle in KNOWN_UPI_HANDLES else 0.5


# --- IFSC -----------------------------------------------------------------
# 4 letters (bank), a literal 0, then 6 letters or digits (branch).
IFSC_RE = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", re.IGNORECASE)

# --- Email ----------------------------------------------------------------
EMAIL_RE = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

# --- PIN code -------------------------------------------------------------
# 6 digits, first digit 1-9, optionally written "411 001". Low score: many
# 6-digit numbers (OTPs, amounts) look identical. Step 4 adds context.
# Not part of a longer number, a decimal/comma amount ("4,50,000", "1.234567"),
# or a space-separated digit group ("987 654 3210").
PIN_RE = re.compile(r"(?<![\d.,])(?<!\d )[1-9]\d{2} ?\d{3}(?!\d|[.,]\d| \d)")


def default_detectors() -> list[RegexDetector]:
    return [
        RegexDetector("aadhaar_regex", EntityType.AADHAAR, AADHAAR_RE, score_aadhaar),
        RegexDetector("pan_regex", EntityType.PAN, PAN_RE, score_pan),
        RegexDetector("phone_regex", EntityType.PHONE, PHONE_RE, fixed(0.85)),
        RegexDetector("upi_regex", EntityType.UPI, UPI_RE, score_upi),
        RegexDetector("ifsc_regex", EntityType.IFSC, IFSC_RE, fixed(0.85)),
        RegexDetector("email_regex", EntityType.EMAIL, EMAIL_RE, fixed(0.95)),
        RegexDetector("pin_regex", EntityType.PIN_CODE, PIN_RE, fixed(0.5)),
    ]


def detect_all(text: str, detectors: list | None = None) -> list[Span]:
    """Run every detector; return all spans sorted by position (overlaps kept).

    Any object with a `detect(text) -> list[Span]` method works as a detector.
    """
    detectors = default_detectors() if detectors is None else detectors
    spans = [span for d in detectors for span in d.detect(text)]
    return sorted(spans, key=lambda s: (s.start, -s.end, s.entity_type.value))
