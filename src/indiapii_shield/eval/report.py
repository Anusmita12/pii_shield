"""Evaluate detectors on the dev and held-out test sets; write Markdown + JSON.

Usage:
    python -m indiapii_shield.eval.report                    # all detectors, comparison table
    python -m indiapii_shield.eval.report --name full        # one detector
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Callable

from indiapii_shield.detectors import detect, detect_all
from indiapii_shield.eval.metrics import Counts, EvalResult, coverage, evaluate
from indiapii_shield.spans import EntityType, Span
from indiapii_shield.synth.generator import Example, load_jsonl

PATTERN_TYPES = ["AADHAAR", "PAN", "PHONE", "UPI", "IFSC", "EMAIL", "PIN_CODE"]
NER_TYPES = ["PERSON", "LOCATION"]
ALL_TYPES = PATTERN_TYPES + NER_TYPES
assert set(ALL_TYPES) == {e.value for e in EntityType}

Predictor = Callable[[str], list[Span]]

# Ablation: switch one component on at a time.
PREDICTORS: dict[str, Predictor] = {
    "baseline_regex": detect_all,
    "regex_context": lambda t: detect(t, use_ner=False, use_context=True),
    "regex_ner": lambda t: detect(t, use_context=False, ner_model="en_core_web_lg"),
    "full_sm": lambda t: detect(t, ner_model="en_core_web_sm"),
    "full": lambda t: detect(t, ner_model="en_core_web_lg"),
}

DATASETS = {"dev": Path("data/generated/dataset.jsonl"), "test": Path("data/generated/test.jsonl")}


def cached(predict: Predictor) -> Predictor:
    """Each text is predicted once, even though it is scored several ways."""
    memo: dict[str, list[Span]] = {}

    def run(text: str) -> list[Span]:
        if text not in memo:
            memo[text] = predict(text)
        return memo[text]

    return run


def _row(name: str, c: Counts) -> str:
    return (f"| {name} | {c.tp + c.fn} | {c.tp} | {c.fp} | {c.fn} | "
            f"{c.precision:.3f} | {c.recall:.3f} | {c.f1:.3f} |")


def _table(result: EvalResult) -> list[str]:
    rows = ["| Entity | Gold | TP | FP | FN | Precision | Recall | F1 |",
            "|--------|-----:|---:|---:|---:|----------:|-------:|---:|"]
    rows += [_row(t, result.overall([t])) for t in ALL_TYPES]
    rows.append(_row("**Overall (pattern types)**", result.overall(PATTERN_TYPES)))
    rows.append(_row("**Overall (all types)**", result.overall(ALL_TYPES)))
    return rows


def _numbers(c: Counts) -> dict:
    return {"tp": c.tp, "fp": c.fp, "fn": c.fn, "precision": round(c.precision, 4),
            "recall": round(c.recall, 4), "f1": round(c.f1, 4)}


def _failure_section(result: EvalResult, max_examples: int = 3) -> list[str]:
    fn = [e for e in result.errors if e.kind == "FN"]
    fp = [e for e in result.errors if e.kind == "FP"]
    lines = ["#### Missed (FN) by entity and format", "", "| Entity | Format | Count |", "|---|---|---:|"]
    for (t, cause), n in Counter((e.entity_type, e.cause) for e in fn).most_common():
        lines.append(f"| {t} | {cause.removeprefix('format:')} | {n} |")
    lines += ["", "#### Wrongly flagged (FP) by entity and cause", "", "| Entity | Cause | Count |", "|---|---|---:|"]
    for (t, cause), n in Counter((e.entity_type, e.cause) for e in fp).most_common():
        lines.append(f"| {t} | {cause} | {n} |")
    lines += ["", "#### Examples", ""]
    seen: Counter = Counter()
    for e in fn + fp:
        key = (e.kind, e.entity_type, e.cause)
        if seen[key] < max_examples:
            seen[key] += 1
            lines.append(f"- {e.kind} {e.entity_type} ({e.cause}): `{e.context}`")
    return lines


def evaluate_one(name: str, split: str, examples: list[Example]) -> tuple[str, dict]:
    predict = cached(PREDICTORS[name])
    md = [f"# Detector evaluation: `{name}` on the {split} set", "",
          "All data is synthetic. Clean = formats the regexes were designed for. "
          "Noisy = realistic formats they were not designed for. "
          + ("The test set uses held-out templates never used to tune the context rules."
             if split == "test" else "The dev set uses the templates the rules were checked on."),
          ""]
    summary: dict = {"name": name, "split": split, "results": {}}
    for variant in ("clean", "noisy"):
        subset = [e for e in examples if e.variant == variant]
        md += [f"## {variant.title()} ({len(subset)} examples)", ""]
        for mode in ("strict", "lenient"):
            r = evaluate(subset, predict, mode=mode)
            summary["results"][f"{variant}_{mode}"] = {
                t: _numbers(r.overall([t])) for t in ALL_TYPES
            } | {"OVERALL_PATTERN": _numbers(r.overall(PATTERN_TYPES)),
                 "OVERALL_ALL": _numbers(r.overall(ALL_TYPES))}
            md += [f"### {mode.title()} matching", ""] + _table(r) + [""]
            if mode == "strict":
                md += _failure_section(r) + [""]
        cov = coverage(subset, predict)
        total = sum(c.total for c in cov.values())
        leaked = sum(c.total - c.full for c in cov.values())
        summary["results"][f"{variant}_leak_rate"] = round(leaked / total, 4) if total else 0.0
        md += ["### Leak rate (any-type coverage)", "",
               "Share of gold spans with at least one non-space character left unmasked.", "",
               "| Entity | Gold | Fully hidden | Leak rate |", "|---|---:|---:|---:|"]
        md += [f"| {t} | {cov[t].total} | {cov[t].full} | {cov[t].leak_rate:.3f} |" for t in ALL_TYPES if t in cov]
        md += [f"| **All** | {total} | {total - leaked} | {leaked / total:.3f} |", ""]
    return "\n".join(md), summary


def comparison_table(summaries: list[dict]) -> str:
    lines = ["# Detector comparison (ablation)", "",
             "Strict matching unless noted. Pattern = the 7 regex entity types. "
             "Leak = share of gold PII spans (all types) not fully hidden by any prediction.", ""]
    for split in ("dev", "test"):
        for variant in ("clean", "noisy"):
            lines += [f"## {split} / {variant}", "",
                      "| Detector | Pattern P | Pattern R | Pattern F1 | PIN P | AADHAAR P | PERSON R (lenient) | LOCATION R (lenient) | All-types F1 | Leak rate |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for s in (s for s in summaries if s["split"] == split):
                st, le = s["results"][f"{variant}_strict"], s["results"][f"{variant}_lenient"]
                p = st["OVERALL_PATTERN"]
                lines.append(
                    f"| {s['name']} | {p['precision']:.3f} | {p['recall']:.3f} | {p['f1']:.3f} | "
                    f"{st['PIN_CODE']['precision']:.3f} | {st['AADHAAR']['precision']:.3f} | "
                    f"{le['PERSON']['recall']:.3f} | {le['LOCATION']['recall']:.3f} | "
                    f"{st['OVERALL_ALL']['f1']:.3f} | {s['results'][f'{variant}_leak_rate']:.3f} |")
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description="Evaluate detectors on the synthetic datasets.")
    p.add_argument("--name", default="all", choices=["all", *PREDICTORS])
    p.add_argument("--out-dir", type=Path, default=Path("reports"))
    a = p.parse_args()
    for split, path in DATASETS.items():
        if not path.exists():
            flag = "" if split == "dev" else " --split test"
            raise SystemExit(f"{path} not found. Run: uv run python -m indiapii_shield.synth.generator{flag}")
    data = {split: load_jsonl(path) for split, path in DATASETS.items()}
    names = list(PREDICTORS) if a.name == "all" else [a.name]
    a.out_dir.mkdir(parents=True, exist_ok=True)
    summaries = []
    for name in names:
        for split, examples in data.items():
            md, summary = evaluate_one(name, split, examples)
            stem = name if split == "dev" else f"{name}_test"
            (a.out_dir / f"{stem}.md").write_text(md + "\n", encoding="utf-8")
            (a.out_dir / f"{stem}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            summaries.append(summary)
            o = summary["results"]["clean_strict"]["OVERALL_ALL"]
            print(f"{name:<15} {split:<4} clean all-types P={o['precision']:.3f} R={o['recall']:.3f} "
                  f"F1={o['f1']:.3f}  leak={summary['results']['clean_leak_rate']:.3f}")
    if a.name == "all":
        (a.out_dir / "comparison.md").write_text(comparison_table(summaries) + "\n", encoding="utf-8")
        print(f"Comparison: {a.out_dir / 'comparison.md'}")


if __name__ == "__main__":
    main()
