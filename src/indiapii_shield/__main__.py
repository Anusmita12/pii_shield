"""Command-line entry point.

    python -m indiapii_shield                        # version and active settings
    python -m indiapii_shield "some text"            # detected PII spans in the text
    python -m indiapii_shield --mask "some text"     # masked text, then the restored text
"""

import sys
from dataclasses import asdict

from indiapii_shield import __version__
from indiapii_shield.config import Settings
from indiapii_shield.detectors import detect
from indiapii_shield.pseudonymize import Vault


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


def show_mask(text: str) -> None:
    vault = Vault()
    masked = vault.mask(text, detect(text))
    restored = vault.restore(masked)
    print("Masked:  ", masked)
    print("Restored:", restored.text)
    print("Exact round trip:", restored.text == text)


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--mask":
        show_mask(" ".join(args[1:]))
    elif args:
        show_spans(" ".join(args))
    else:
        show_settings()


if __name__ == "__main__":
    main()
