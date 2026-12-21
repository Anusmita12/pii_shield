"""Command-line entry point.

    python -m indiapii_shield                 # version and active settings
    python -m indiapii_shield "some text"     # detected PII spans in the text
"""

import sys
from dataclasses import asdict

from indiapii_shield import __version__
from indiapii_shield.config import Settings
from indiapii_shield.detectors import detect


def show_settings() -> None:
    settings = Settings.from_env()
    print(f"IndiaPII Shield {__version__}")
    for key, value in asdict(settings).items():
        print(f"  {key} = {value}")


def show_spans(text: str) -> None:
    spans = detect(text)
    if not spans:
        print("No PII detected.")
        return
    for s in spans:
        print(f"{s.start:>4}-{s.end:<4} {s.entity_type.value:<9} {s.score:.2f}  {s.text!r}  ({s.source})")


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if args:
        show_spans(" ".join(args))
    else:
        show_settings()


if __name__ == "__main__":
    main()
