"""Context rules: use the words around a candidate to keep, drop or re-score it,
then resolve overlapping spans so each character belongs to at most one span.

The rules are written from general knowledge of how these numbers appear in
Indian text (OTP messages, order numbers, amounts), and were checked only on
the DEV templates. The held-out TEST templates are never used to tune them.
"""

from __future__ import annotations

import re
from dataclasses import replace

from indiapii_shield.spans import EntityType, Span

BEFORE_CHARS = 20  # how far back to look for keywords
AFTER_CHARS = 30  # how far ahead to look for keywords

# Words that say "this number is NOT personal": codes, references, money.
# Taken from the DEV templates plus generic OTP wording ("code",
# "verification"). Words that appear only in the TEST templates (booking,
# consignment, UTR, policy, ...) are deliberately left out, so the test set
# measures how well the rules generalise.
NEGATIVE_WORDS = re.compile(
    r"\b(otp|code|verification|order|ref|reference|invoice|txn|ticket|"
    r"amount|total|rent|budget)\b"
)
# A currency marker right before the number: "₹450000", "INR 450000", "Rs. 450000".
CURRENCY_BEFORE = re.compile(r"(₹|\brs\.?|\binr)\s*$")

# Words that say "this number IS the thing the regex thinks it is".
POSITIVE_WORDS = {
    EntityType.AADHAAR: re.compile(r"\b(aadhaar|aadhar|uid|uidai)\b"),
    EntityType.PIN_CODE: re.compile(r"\b(pin|pincode|postal|zip|address)\b"),
    EntityType.PHONE: re.compile(r"\b(phone|mobile|mob|call|contact|whatsapp|number|tel)\b"),
}

# Numeric entity types whose shape is shared with harmless numbers.
NUMERIC_TYPES = {EntityType.AADHAAR, EntityType.PIN_CODE, EntityType.PHONE}

# NER sometimes labels our own keywords as a person or place.
NER_STOPWORDS = {"aadhaar", "aadhar", "pan", "otp", "ifsc", "upi", "kyc", "uid", "hr"}


def _before(text: str, span: Span) -> str:
    """Up to BEFORE_CHARS before the span, widened to start on a whole word,
    so "contact" is not cut to "ontact"."""
    start = max(0, span.start - BEFORE_CHARS)
    while start > 0 and text[start - 1].isalnum():
        start -= 1
    return text[start:span.start].lower()


def _after(text: str, span: Span) -> str:
    """Up to AFTER_CHARS after the span, widened to end on a whole word,
    so "refund" is not cut to "ref" (which would match a negative word)."""
    end = min(len(text), span.end + AFTER_CHARS)
    while end < len(text) and text[end].isalnum():
        end += 1
    return text[span.end:end].lower()


# A person or place name never continues past a line break, a "|" or a digit.
_NER_CUT = re.compile(r"[\n|0-9@]")


def clean_ner_span(span: Span) -> Span | None:
    """Trim an NER span at the first line break, "|", digit or "@"
    ("Dalbir Lal\ndalbir_lal49@..." -> "Dalbir Lal"); drop it if nothing useful is left."""
    cut = _NER_CUT.search(span.text)
    text = span.text[:cut.start()] if cut else span.text
    if cut and cut.group() not in "\n|" and text and not text[-1].isspace():
        # A digit or "@" cut landed mid-word ("... via darika_"): drop the partial word too.
        text = text.rsplit(" ", 1)[0] if " " in text else ""
    text = text.rstrip(" ,.:;-_")
    # A real name never contains an ID keyword ("My Aadhaar", "PAN Card").
    if not text.strip() or NER_STOPWORDS & set(re.findall(r"[a-z]+", text.lower())):
        return None
    if text == span.text:
        return span
    return replace(span, end=span.start + len(text), text=text)


def adjust(text: str, span: Span) -> Span | None:
    """Return the span (maybe re-scored) or None to drop it."""
    if span.source.startswith("ner_"):
        return clean_ner_span(span)

    if span.entity_type not in NUMERIC_TYPES:
        return span

    before, after = _before(text, span), _after(text, span)
    pos_end = _last_match_end(POSITIVE_WORDS[span.entity_type], before)
    neg_end = _last_match_end(NEGATIVE_WORDS, before)

    # 1. A matching keyword just before wins, if it is the NEAREST keyword:
    #    "PIN 411001" is kept, but in "PIN 411001. OTP 482913" the OTP is
    #    closer to "OTP" than to "PIN".
    if pos_end > neg_end:
        return replace(span, score=max(span.score, 0.95), source=span.source + "+ctx")
    # 2. Money: "₹450000" is an amount, not a PIN code or ID.
    if CURRENCY_BEFORE.search(before):
        return None
    # 3. Code/reference/money words nearby (either side): "OTP 482913",
    #    "Order 498807398882", "482913 is your verification code".
    if neg_end >= 0 or NEGATIVE_WORDS.search(after):
        return None
    return span


def _last_match_end(pattern: re.Pattern[str], s: str) -> int:
    """End position of the last match in s, or -1 if none."""
    ends = [m.end() for m in pattern.finditer(s)]
    return ends[-1] if ends else -1


def resolve_overlaps(spans: list[Span]) -> list[Span]:
    """Keep non-overlapping spans. Priority: pattern (regex) spans before NER
    guesses, because they are validated by format/checksum; then longer spans;
    then higher score."""
    kept: list[Span] = []

    def priority(s: Span) -> tuple:
        return (s.source.startswith("ner_"), -(s.end - s.start), -s.score, s.start)

    for s in sorted(spans, key=priority):
        if all(s.end <= k.start or k.end <= s.start for k in kept):
            kept.append(s)
    return sorted(kept, key=lambda s: s.start)


def apply_context(text: str, spans: list[Span]) -> list[Span]:
    adjusted = [a for s in spans if (a := adjust(text, s)) is not None]
    return resolve_overlaps(adjusted)
