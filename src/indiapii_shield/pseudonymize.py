"""Pseudonymize (mask) and restore.

Masking replaces each detected span with a placeholder such as [PERSON_1].
The same value always gets the same placeholder within one conversation, so
the model can still tell who did what. The mapping lives only in memory, in
a Vault object; it is never written to disk or logged.

Restoring finds placeholders in the model's answer, including common ways a
model mangles them ("[PERSON 1]", "person_1", "{PERSON_1}"), and puts the
real values back. Anything it cannot restore is reported, not hidden.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field

from indiapii_shield.spans import EntityType, Span

# --- placeholder syntax ---------------------------------------------------

def placeholder(entity_type: EntityType, n: int) -> str:
    return f"[{entity_type.value}_{n}]"


def _type_pattern(etype: EntityType) -> str:
    # PIN_CODE may come back as "PIN CODE" or "PIN-CODE".
    return etype.value.replace("_", r"[ _-]?")


_TYPES = "|".join(_type_pattern(t) for t in sorted(EntityType, key=lambda t: -len(t.value)))

# 1) bracketed, tolerant inside, but the closing bracket must MATCH the opening
#    one: [PERSON_1], [PERSON 1], [person-1], {PERSON_1}, <PERSON_1>,
#    [[PERSON_1]], (PERSON_1). Matching matters: in "(Aadhaar [AADHAAR_1])"
#    the final ")" belongs to the sentence, not to the placeholder.
# 2) bare, strict: PERSON_1 (underscore required, so "person 1" in normal prose is not touched)
_BRACKETS = [(r"\[\[", r"\]\]"), (r"\[", r"\]"), (r"\{", r"\}"), (r"<", r">"), (r"\(", r"\)")]
_INNER = rf"\s*({_TYPES})[ _-]?(\d+)\s*"
PLACEHOLDER_RE = re.compile(
    "|".join(f"{o}{_INNER}{c}" for o, c in _BRACKETS) + rf"|\b({_TYPES})_(\d+)\b",
    re.IGNORECASE,
)


def _canonical(match: re.Match[str]) -> str:
    """Turn any accepted variant into the exact form we issued: [TYPE_N]."""
    # Exactly one alternative matched: its (type, number) pair is the only non-empty pair.
    groups = [g for g in match.groups() if g is not None]
    raw_type, number = groups[0], int(groups[1])
    etype = re.sub(r"[ _-]", "", raw_type).upper()
    for t in EntityType:
        if t.value.replace("_", "") == etype:
            return placeholder(t, number)
    raise AssertionError(f"unreachable: {raw_type!r}")


# --- value normalisation (so the same value gets the same placeholder) ----

def normalize(entity_type: EntityType, value: str) -> str:
    """A key that is equal for different spellings of the same value."""
    if entity_type == EntityType.PHONE:
        digits = re.sub(r"\D", "", value)
        return digits[-10:]  # drop +91 / 0091 / 0 prefixes
    if entity_type in (EntityType.AADHAAR, EntityType.PIN_CODE):
        return re.sub(r"\D", "", value)
    if entity_type in (EntityType.PAN, EntityType.IFSC):
        return re.sub(r"\s|-", "", value).upper()
    if entity_type in (EntityType.EMAIL, EntityType.UPI):
        return value.strip().lower()
    # PERSON, LOCATION: ignore case and extra spaces
    return " ".join(value.split()).casefold()


# --- the vault ------------------------------------------------------------

@dataclass
class RestoreResult:
    text: str
    restored: int = 0  # placeholders replaced by real values
    variants_fixed: int = 0  # of those, how many were mangled forms
    unknown: list[str] = field(default_factory=list)  # placeholder-like tokens we never issued


class Vault:
    """One conversation's reversible mapping, kept only in memory."""

    def __init__(self) -> None:
        self._by_key: dict[tuple[EntityType, str], str] = {}  # (type, normalized) -> placeholder
        self._by_placeholder: dict[str, str] = {}  # placeholder -> original text (first spelling seen)
        self._counters: dict[EntityType, int] = defaultdict(int)
        self._reserved: set[str] = set()  # placeholder-like strings the USER typed

    def __repr__(self) -> str:
        # Never print real values (they could end up in logs).
        return f"<Vault {len(self._by_placeholder)} placeholders>"

    def __len__(self) -> int:
        return len(self._by_placeholder)

    def clear(self) -> None:
        self.__init__()

    def _placeholder_for(self, span: Span) -> str:
        key = (span.entity_type, normalize(span.entity_type, span.text))
        if key not in self._by_key:
            while True:
                self._counters[span.entity_type] += 1
                ph = placeholder(span.entity_type, self._counters[span.entity_type])
                if ph not in self._reserved:  # skip numbers the user already typed
                    break
            self._by_key[key] = ph
            self._by_placeholder[ph] = span.text
        return self._by_key[key]

    def mask(self, text: str, spans: list[Span]) -> str:
        """Replace each span with its placeholder. Spans must not overlap."""
        ordered = sorted(spans, key=lambda s: s.start)
        for a, b in zip(ordered, ordered[1:]):
            if b.start < a.end:
                raise ValueError(f"overlapping spans: {a.start}-{a.end} and {b.start}-{b.end}")
        for s in ordered:
            if text[s.start:s.end] != s.text:
                raise ValueError(f"span text does not match the input at {s.start}-{s.end}")

        # Remember placeholder-like strings already in the user's text, so we
        # never issue the same string and restore never touches them.
        self._reserved |= {_canonical(m) for m in PLACEHOLDER_RE.finditer(text)}

        out, pos = [], 0
        for s in ordered:
            out.append(text[pos:s.start])
            out.append(self._placeholder_for(s))
            pos = s.end
        out.append(text[pos:])
        return "".join(out)

    def restore(self, text: str) -> RestoreResult:
        result = RestoreResult(text="")

        def swap(m: re.Match[str]) -> str:
            canon = _canonical(m)
            if canon in self._by_placeholder:
                result.restored += 1
                if m.group() != canon:
                    result.variants_fixed += 1
                return self._by_placeholder[canon]
            result.unknown.append(m.group())
            return m.group()  # leave anything we did not issue untouched

        result.text = PLACEHOLDER_RE.sub(swap, text)
        return result
