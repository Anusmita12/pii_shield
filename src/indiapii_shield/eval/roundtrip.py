"""Round-trip check: detect -> mask -> restore must give back the original text.

Usage:
    python -m indiapii_shield.eval.roundtrip
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from indiapii_shield.detectors import detect
from indiapii_shield.eval.report import DATASETS
from indiapii_shield.pseudonymize import Vault
from indiapii_shield.synth.generator import load_jsonl


def check(texts: list[str]) -> tuple[int, list[tuple[str, str, str]], Counter]:
    """Return (n_ok, failures as (original, masked, restored), placeholder counts)."""
    ok, failures, counts = 0, [], Counter()
    for text in texts:
        vault = Vault()  # one conversation per example
        masked = vault.mask(text, detect(text))
        restored = vault.restore(masked)
        counts["placeholders"] += len(vault)
        counts["unknown"] += len(restored.unknown)
        if restored.text == text:
            ok += 1
        else:
            failures.append((text, masked, restored.text))
    return ok, failures, counts


def main() -> None:
    p = argparse.ArgumentParser(description="Check that masking is exactly reversible.")
    p.add_argument("--out", type=Path, default=Path("reports/roundtrip.md"))
    a = p.parse_args()
    lines = ["# Round-trip check: detect → mask → restore", "",
             "| Split | Variant | Examples | Exact round trips | Placeholders issued | Unknown tokens |",
             "|---|---|---:|---:|---:|---:|"]
    all_failures = []
    for split, path in DATASETS.items():
        examples = load_jsonl(path)
        for variant in ("clean", "noisy"):
            texts = [e.text for e in examples if e.variant == variant]
            ok, failures, counts = check(texts)
            all_failures += failures
            lines.append(f"| {split} | {variant} | {len(texts)} | {ok} ({ok / len(texts):.1%}) | "
                         f"{counts['placeholders']} | {counts['unknown']} |")
            print(f"{split:<4} {variant:<5} {ok}/{len(texts)} exact round trips")
    lines += ["", f"## Failures ({len(all_failures)})", ""]
    for original, masked, restored in all_failures[:20]:
        lines += [f"- original: `{original!r}`", f"  - masked: `{masked!r}`", f"  - restored: `{restored!r}`"]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report: {a.out}")


if __name__ == "__main__":
    main()
