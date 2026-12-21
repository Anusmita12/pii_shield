"""Fill sentence templates with synthetic values and record exact gold spans.

Usage:
    python -m indiapii_shield.synth.generator --n-clean 600 --n-noisy 300 --seed 42
"""

from __future__ import annotations

import argparse
import json
import random
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from faker import Faker

from indiapii_shield.synth import values as V

# {SLOT} placeholders. A trailing digit means "a second, different value of
# the same type" (PERSON2), while repeating {PERSON} reuses the same value.
TEMPLATES: list[tuple[str, str]] = [
    ("complaint", "Hi, I'm {PERSON} from {LOCATION}. My Aadhaar is {AADHAAR} and my phone is {PHONE}. My refund of {AMOUNT} is 3 weeks late (order {ORDER_REF}). Please help."),
    ("kyc", "KYC details: Name: {PERSON}, PAN: {PAN}, Aadhaar: {AADHAAR}, Address: {LOCATION} - {PIN_CODE}. Contact {EMAIL}."),
    ("chat_upi", "hey can u send {AMOUNT} to {UPI}? it's for {PERSON}'s birthday gift. call me on {PHONE} if it fails"),
    ("bank_transfer", "Please transfer {AMOUNT} to account holder {PERSON}, IFSC {IFSC}, branch {LOCATION}. Reference {TXN}."),
    ("otp_delivery", "Your OTP for login is {OTP}. Do not share it. Order {ORDER_REF} will reach {LOCATION} {PIN_CODE} by {DATE}."),
    ("job_application", "Dear HR, I am {PERSON}, applying for the analyst role. Reach me at {EMAIL} or {PHONE}. My PAN is {PAN}."),
    ("hospital", "Appointment confirmed for {PERSON} on {DATE}. Patient phone: {PHONE}. Hospital: City Care, {LOCATION} {PIN_CODE}."),
    ("rent", "Rent agreement between {PERSON} (Aadhaar {AADHAAR}) and {PERSON2} (PAN {PAN}). Monthly rent {AMOUNT}."),
    ("support_ticket", "Ticket {TICKET}: customer {PERSON} says UPI payment to {UPI} failed on {DATE}. Amount {AMOUNT}."),
    ("invoice_no_pii", "Invoice {TXN} dated {DATE}: total {AMOUNT}, order {ORDER_REF}. Thank you for shopping."),
    ("meeting_no_pii", "Meeting moved to {DATE}. Budget approved: {AMOUNT}. Ref {ORDER_REF}, OTP {OTP}."),
    ("number_change", "{PERSON} here. My new number is {PHONE}, old one was {PHONE2}. Email me at {EMAIL}."),
    ("documents", "Send the documents to {PERSON}, {LOCATION} {PIN_CODE}. Mobile {PHONE}. Bank IFSC {IFSC}."),
    ("summarise", "Can you summarise this: {PERSON} from {LOCATION} reported that {PERSON2} has not repaid {AMOUNT} sent via {UPI} on {DATE}."),
    ("verification", "Verification: Aadhaar {AADHAAR}, mobile {PHONE}, email {EMAIL}, PAN {PAN}."),
    ("delivery", "Delivery for {PERSON} at {LOCATION}, PIN {PIN_CODE}. OTP {OTP}. Call {PHONE} on arrival."),
]

SLOT_RE = re.compile(r"\{([A-Z_]+?)(\d?)\}")


@dataclass
class LabeledSpan:
    start: int
    end: int
    label: str  # entity type for gold spans, distractor kind for distractors
    text: str
    fmt: str = ""  # which format was used, for failure analysis


@dataclass
class Example:
    id: str
    template: str
    variant: str  # "clean" or "noisy"
    text: str
    spans: list[LabeledSpan] = field(default_factory=list)  # gold PII
    distractors: list[LabeledSpan] = field(default_factory=list)  # non-PII look-alikes
    synthetic: bool = True


class Generator:
    def __init__(self, seed: int) -> None:
        self.rng = random.Random(seed)
        self.fake = Faker("en_IN")
        self.fake.seed_instance(seed)

    def _person(self) -> tuple[str, str]:
        return self.fake.first_name(), self.fake.last_name()

    def _raw_value(self, entity: str, people: dict[str, tuple[str, str]]) -> str:
        first, last = people["PERSON"]
        r = self.rng
        if entity == "AADHAAR":
            return V.aadhaar(r)
        if entity == "PAN":
            return V.pan(r, last)
        if entity == "PHONE":
            return V.mobile(r)
        if entity == "UPI":
            return V.upi(r, first)
        if entity == "IFSC":
            return V.ifsc(r)
        if entity == "EMAIL":
            return V.email(r, first, last)
        if entity == "PIN_CODE":
            return V.pin_code(r)
        if entity == "LOCATION":
            return self.fake.city()
        raise ValueError(f"no generator for {entity}")

    def make(self, idx: int, variant: str) -> Example:
        template_id, template = self.rng.choice(TEMPLATES)
        filled: dict[str, tuple[str, str, str | None]] = {}  # slot -> (text, fmt, entity)
        # Pick the main person up front, so UPI IDs and emails can be built from
        # their name even when those slots come before {PERSON} in the template.
        people: dict[str, tuple[str, str]] = {"PERSON": self._person()}
        text_parts: list[str] = []
        ex = Example(id=f"{variant}-{idx:04d}", template=template_id, variant=variant, text="")
        pos = 0  # length of the text built so far = start offset of the next value
        last_end = 0  # end of the previous {SLOT} in the template

        for m in SLOT_RE.finditer(template):
            literal = template[last_end:m.start()]
            text_parts.append(literal)
            pos += len(literal)
            last_end = m.end()
            name, slot = m.group(1), m.group(1) + m.group(2)

            if slot not in filled:
                if name in V.DISTRACTOR_KINDS:
                    filled[slot] = (V.distractor(name, self.rng), "", None)
                else:
                    if name == "PERSON":
                        # {PERSON} is the main person; {PERSON2} is someone else.
                        first, last = people["PERSON"] if slot == "PERSON" else self._person()
                        raw = f"{first} {last}"
                    else:
                        raw = self._raw_value(name, people)
                    fmt_name, fmt = self.rng.choice(list(V.FORMATS[name][variant].items()))
                    filled[slot] = (fmt(raw), fmt_name, name)

            value, fmt_name, entity = filled[slot]
            span = LabeledSpan(pos, pos + len(value), entity or name, value, fmt_name)
            (ex.spans if entity else ex.distractors).append(span)
            text_parts.append(value)
            pos += len(value)

        text_parts.append(template[last_end:])
        ex.text = "".join(text_parts)
        return ex


def generate(n_clean: int, n_noisy: int, seed: int) -> list[Example]:
    gen = Generator(seed)
    return [gen.make(i, "clean") for i in range(n_clean)] + [
        gen.make(i, "noisy") for i in range(n_noisy)
    ]


def save_jsonl(examples: list[Example], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for ex in examples:
            f.write(json.dumps(asdict(ex), ensure_ascii=False) + "\n")


def load_jsonl(path: Path) -> list[Example]:
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            d["spans"] = [LabeledSpan(**s) for s in d["spans"]]
            d["distractors"] = [LabeledSpan(**s) for s in d["distractors"]]
            out.append(Example(**d))
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="Generate the synthetic Indian-PII dataset.")
    p.add_argument("--n-clean", type=int, default=600)
    p.add_argument("--n-noisy", type=int, default=300)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", type=Path, default=Path("data/generated/dataset.jsonl"))
    a = p.parse_args()
    examples = generate(a.n_clean, a.n_noisy, a.seed)
    save_jsonl(examples, a.out)
    n_spans = sum(len(e.spans) for e in examples)
    print(f"Wrote {len(examples)} examples ({n_spans} gold PII spans) to {a.out}")


if __name__ == "__main__":
    main()
