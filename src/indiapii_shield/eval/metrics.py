"""Precision, recall and F1 per entity type, plus error records for analysis.

Two ways to decide whether a prediction "matches" a gold span:

- strict:  same type AND exactly the same start and end.
- lenient: same type AND the two spans overlap by at least one character.

Strict tells us if masking would cover exactly the right characters.
Lenient tells us if the detector at least found the right thing.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Iterable, Literal

from indiapii_shield.spans import Span
from indiapii_shield.synth.generator import Example, LabeledSpan

Mode = Literal["strict", "lenient"]


@dataclass
class Counts:
    tp: int = 0  # true positives: correct detections
    fp: int = 0  # false positives: flagged, but not real PII of that type
    fn: int = 0  # false negatives: real PII that was missed

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if self.tp + self.fp else 0.0

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if self.tp + self.fn else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0


@dataclass
class Error:
    example_id: str
    kind: Literal["FN", "FP"]
    entity_type: str
    text: str
    cause: str  # FN: gold format; FP: what the flagged text really was
    context: str


@dataclass
class EvalResult:
    counts: dict[str, Counts] = field(default_factory=lambda: defaultdict(Counts))
    errors: list[Error] = field(default_factory=list)

    def overall(self, types: Iterable[str]) -> Counts:
        total = Counts()
        for t in types:
            c = self.counts.get(t, Counts())
            total.tp, total.fp, total.fn = total.tp + c.tp, total.fp + c.fp, total.fn + c.fn
        return total


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


def _matches(g: LabeledSpan, p: Span, mode: Mode) -> bool:
    if g.label != p.entity_type.value:
        return False
    if mode == "strict":
        return (g.start, g.end) == (p.start, p.end)
    return _overlaps(g.start, g.end, p.start, p.end)


def _fp_cause(ex: Example, p: Span) -> str:
    """Explain a false positive: which distractor or other entity it sat on."""
    for d in ex.distractors:
        if _overlaps(d.start, d.end, p.start, p.end):
            return f"distractor:{d.label}"
    for g in ex.spans:
        if _overlaps(g.start, g.end, p.start, p.end):
            if g.label == p.entity_type.value:
                return "boundary_mismatch"  # right type, wrong start/end
            return f"other_entity:{g.label}"
    return "other_text"


def _context(text: str, start: int, end: int, width: int = 25) -> str:
    left = text[max(0, start - width):start]
    right = text[end:end + width]
    return f"{left}[[{text[start:end]}]]{right}".replace("\n", "\\n")


@dataclass
class Coverage:
    """Privacy view: is each gold span hidden by SOME prediction, whatever its type?"""

    total: int = 0
    full: int = 0  # every character of the gold span is inside some prediction
    partial: int = 0  # some, but not all, characters are covered

    @property
    def leak_rate(self) -> float:
        """Fraction of gold spans with at least one character left visible."""
        return (self.total - self.full) / self.total if self.total else 0.0


def coverage(examples: Iterable[Example], predict) -> dict[str, Coverage]:
    out: dict[str, Coverage] = defaultdict(Coverage)
    for ex in examples:
        covered = [False] * len(ex.text)
        for p in predict(ex.text):
            for i in range(p.start, p.end):
                covered[i] = True
        for g in ex.spans:
            # Whitespace inside a span (e.g. "2345 6789") does not leak anything.
            chars = [covered[i] for i in range(g.start, g.end) if not ex.text[i].isspace()]
            c = out[g.label]
            c.total += 1
            if all(chars):
                c.full += 1
            elif any(chars):
                c.partial += 1
    return out


def evaluate(
    examples: Iterable[Example],
    predict,  # callable: text -> list[Span]
    mode: Mode = "strict",
) -> EvalResult:
    """One-to-one matching per example: each gold and each prediction is used at most once."""
    result = EvalResult()
    for ex in examples:
        preds = predict(ex.text)
        used = [False] * len(preds)
        for g in ex.spans:
            hit = next(
                (i for i, p in enumerate(preds) if not used[i] and _matches(g, p, mode)), None
            )
            if hit is None:
                result.counts[g.label].fn += 1
                result.errors.append(
                    Error(ex.id, "FN", g.label, g.text, f"format:{g.fmt}", _context(ex.text, g.start, g.end))
                )
            else:
                used[hit] = True
                result.counts[g.label].tp += 1
        for i, p in enumerate(preds):
            if not used[i]:
                t = p.entity_type.value
                result.counts[t].fp += 1
                result.errors.append(
                    Error(ex.id, "FP", t, p.text, _fp_cause(ex, p), _context(ex.text, p.start, p.end))
                )
    return result
