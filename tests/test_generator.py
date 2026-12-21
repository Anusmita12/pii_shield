import random

from indiapii_shield.detectors.checksums import verhoeff_is_valid
from indiapii_shield.synth import values as V
from indiapii_shield.synth.generator import TEMPLATES, generate, load_jsonl, save_jsonl
from indiapii_shield.spans import EntityType


def test_gold_and_distractor_offsets_point_at_their_text():
    for ex in generate(150, 150, seed=1):
        assert "{" not in ex.text, f"unfilled slot in {ex.id}: {ex.text}"
        for s in ex.spans + ex.distractors:
            assert ex.text[s.start:s.end] == s.text


def test_same_seed_same_data_different_seed_different_data():
    a = [e.text for e in generate(20, 10, seed=5)]
    b = [e.text for e in generate(20, 10, seed=5)]
    c = [e.text for e in generate(20, 10, seed=6)]
    assert a == b
    assert a != c


def test_variants_use_only_their_own_formats():
    for ex in generate(100, 100, seed=2):
        for s in ex.spans:
            assert s.fmt in V.FORMATS[s.label][ex.variant], (ex.variant, s.label, s.fmt)


def test_labels_are_known_entity_types():
    known = {e.value for e in EntityType}
    for ex in generate(100, 50, seed=3):
        assert {s.label for s in ex.spans} <= known
        assert {d.label for d in ex.distractors} <= V.DISTRACTOR_KINDS


def test_repeated_slot_reuses_value_and_numbered_slot_differs():
    rng_examples = [e for e in generate(400, 0, seed=4) if e.template == "rent"]
    assert rng_examples, "expected some rent examples"
    for ex in rng_examples:
        people = [s.text for s in ex.spans if s.label == "PERSON"]
        assert len(people) == 2 and people[0] != people[1]


def test_generated_aadhaar_values_pass_checksum():
    rng = random.Random(0)
    for _ in range(200):
        v = V.aadhaar(rng)
        assert len(v) == 12 and v[0] in "23456789" and verhoeff_is_valid(v)


def test_emails_use_reserved_domains_and_ascii():
    for ex in generate(300, 0, seed=8):
        for s in ex.spans:
            if s.label == "EMAIL":
                assert s.text.isascii()
                assert s.text.split("@")[1] in {"example.com", "example.org", "example.net"}


def test_every_template_slot_is_known():
    import re
    known = set(V.FORMATS) | V.DISTRACTOR_KINDS
    for _, t in TEMPLATES:
        for name in re.findall(r"\{([A-Z_]+?)\d?\}", t):
            assert name in known, name


def test_jsonl_round_trip(tmp_path):
    examples = generate(5, 5, seed=9)
    path = tmp_path / "d.jsonl"
    save_jsonl(examples, path)
    assert load_jsonl(path) == examples
