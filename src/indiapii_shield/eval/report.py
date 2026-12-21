"""Evaluate a detector on the dataset and write a Markdown + JSON report.

Usage:
    python -m indiapii_shield.eval.report --name baseline_regex
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from indiapii_shield.detectors import detect_all
from indiapii_shield.eval.metrics import EvalResult, evaluate
from indiapii_shield.spans import EntityType
from indiapii_shield.synth.generator import Example, load_jsonl

PATTERN_TYPES = ["AADHAAR", "PAN", "PHONE", "UPI", "IFSC", "EMAIL", "PIN_CODE"]
NER_TYPES = ["PERSON", "LOCATION"]
ALL_TYPES = PATTERN_TYPES + NER_TYPES
assert set(ALL_TYPES) == {e.value for e in EntityType}

PREDICTORS = {"baseline_regex": detect_all}


def _table(result: EvalResult) -> list[str]:
    rows = [
        "| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |",
        "|--------|-----:|---:|---:|---:|----------:|-------:|---:|",
    ]

    def row(name: str, c) -> str:
        return (
            f"| {name} | {c.tp + c.fn} | {c.tp} | {c.fp} | {c.fn} | "
            f"{c.precision:.3f} | {c.recall:.3f} | {c.f1:.3f} |"
        )

    for t in ALL_TYPES:
        rows.append(row(t, result.counts.get(t, result.overall([]))))
    rows.append(row("**Overall (pattern types)**", result.overall(PATTERN_TYPES)))
    rows.append(row("**Overall (all types)**", result.overall(ALL_TYPES)))
    return rows


def _summary(result: EvalResult) -> dict:
    out = {}
    for t in ALL_TYPES + ["OVERALL_PATTERN", "OVERALL_ALL"]:
        if t == "OVERALL_PATTERN":
            c = result.overall(PATTERN_TYPES)
        elif t == "OVERALL_ALL":
            c = result.overall(ALL_TYPES)
        else:
            c = result.overall([t])
        out[t] = {"tp": c.tp, "fp": c.fp, "fn": c.fn, "precision": round(c.precision, 4),
                  "recall": round(c.recall, 4), "f1": round(c.f1, 4)}
    return out


def _failure_section(result: EvalResult, max_examples: int = 3) -> list[str]:
    lines = []
    fn = [e for e in result.errors if e.kind == "FN" and e.entity_type in PATTERN_TYPES]
    fp = [e for e in result.errors if e.kind == "FP"]

    lines += ["#### Missed (FN) by entity and format", "", "| Entity | Format | Count |", "|---|---|---:|"]
    for (t, cause), n in sorted(Counter((e.entity_type, e.cause) for e in fn).items(), key=lambda x: -x[1]):
        lines.append(f"| {t} | {cause.removeprefix('format:')} | {n} |")
    lines += ["", "#### Wrongly flagged (FP) by entity and cause", "", "| Entity | Cause | Count |", "|---|---|---:|"]
    for (t, cause), n in sorted(Counter((e.entity_type, e.cause) for e in fp).items(), key=lambda x: -x[1]):
        lines.append(f"| {t} | {cause} | {n} |")

    lines += ["", "#### Examples", ""]
    seen: Counter = Counter()
    for e in fn + fp:
        key = (e.kind, e.entity_type, e.cause)
        if seen[key] < max_examples:
            seen[key] += 1
            lines.append(f"- {e.kind} {e.entity_type} ({e.cause}): `{e.context}`")
    return lines


def build_report(name: str, examples: list[Example]) -> tuple[str, dict]:
    predict = PREDICTORS[name]
    md = [f"# Detector evaluation: `{name}`", ""]
    md += [
        "All data is synthetic. Clean = formats the detectors were designed for. "
        "Noisy = realistic formats they were not designed for. "
        "PERSON and LOCATION have no detector yet (step 4), so their recall is 0 by construction.",
        "",
    ]
    summary: dict = {"name": name, "n_examples": {}, "results": {}}
    for variant in ("clean", "noisy"):
        subset = [e for e in examples if e.variant == variant]
        summary["n_examples"][variant] = len(subset)
        md += [f"## {variant.title()} set ({len(subset)} examples)", ""]
        for mode in ("strict", "lenient"):
            result = evaluate(subset, predict, mode=mode)
            summary["results"][f"{variant}_{mode}"] = _summary(result)
            md += [f"### {mode.title()} matching", ""] + _table(result) + [""]
            if mode == "strict":
                md += _failure_section(result) + [""]
    return "\n".join(md), summary


def main() -> None:
    p = argparse.ArgumentParser(description="Evaluate a detector on the synthetic dataset.")
    p.add_argument("--name", default="baseline_regex", choices=sorted(PREDICTORS))
    p.add_argument("--data", type=Path, default=Path("data/generated/dataset.jsonl"))
    p.add_argument("--out-dir", type=Path, default=Path("reports"))
    a = p.parse_args()
    if not a.data.exists():
        raise SystemExit(f"{a.data} not found. Run: uv run python -m indiapii_shield.synth.generator")
    md, summary = build_report(a.name, load_jsonl(a.data))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / f"{a.name}.md").write_text(md + "\n", encoding="utf-8")
    (a.out_dir / f"{a.name}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for key, res in summary["results"].items():
        o = res["OVERALL_PATTERN"]
        print(f"{key:<16} pattern types  P={o['precision']:.3f}  R={o['recall']:.3f}  F1={o['f1']:.3f}")
    print(f"Report: {a.out_dir / (a.name + '.md')}")


if __name__ == "__main__":
    main()
