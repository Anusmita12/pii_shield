from indiapii_shield.detectors.context import apply_context
from indiapii_shield.detectors.regex_detectors import (
    RegexDetector,
    default_detectors,
    detect_all,
)
from indiapii_shield.spans import Span


def detect(
    text: str,
    use_ner: bool = True,
    use_context: bool = True,
    ner_model: str | None = None,
) -> list[Span]:
    """The full detection pipeline: regex (+ NER) (+ context rules and overlap resolution).

    ner_model defaults to the INDIAPII_NER_MODEL setting (en_core_web_lg).
    """
    detectors: list = default_detectors()
    if use_ner:
        from indiapii_shield.config import Settings
        from indiapii_shield.detectors.ner import NerDetector  # imports spaCy only when needed

        detectors.append(NerDetector(ner_model or Settings.from_env().ner_model))
    spans = detect_all(text, detectors)
    return apply_context(text, spans) if use_context else spans


__all__ = ["RegexDetector", "apply_context", "default_detectors", "detect", "detect_all"]
