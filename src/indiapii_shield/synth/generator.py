"""Fill sentence templates with synthetic values and record exact gold spans.

Usage:
    python -m indiapii_shield.synth.generator                      # dev set
    python -m indiapii_shield.synth.generator --split test         # held-out test set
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
#
# DEV templates: used while building and tuning detectors and context rules.
DEV_TEMPLATES: list[tuple[str, str]] = [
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

# HELD-OUT TEST templates: different wording and layouts. Written before the
# context rules and never used to tune them; only for final measurement.
TEST_TEMPLATES: list[tuple[str, str]] = [
    ("t_booking", "Booking ID {ORDER_REF} confirmed. Guest: {PERSON}, mobile {PHONE}. Check-in at Hotel Sunrise, {LOCATION} on {DATE}."),
    ("t_code_no_pii", "{OTP} is your verification code. It is valid for 10 minutes. Never share this code."),
    ("t_signature", "Regards,\n{PERSON}\n{EMAIL} | {PHONE}"),
    ("t_shipping", "Shipping address: 14, MG Road, {LOCATION}, {PIN_CODE}. Consignment no. {ORDER_REF}. COD amount {AMOUNT}."),
    ("t_utr", "UTR {ORDER_REF}: {AMOUNT} credited from {PERSON} via {UPI} on {DATE}."),
    ("t_patient", "Patient: {PERSON} | Age 34 | UID {AADHAAR} | Ward 7, {LOCATION} Civil Hospital"),
    ("t_kyc_chat", "Pls update my KYC. pan {PAN}, aadhar {AADHAAR}. my mail is {EMAIL}"),
    ("t_beneficiary", "Beneficiary {PERSON2} added. IFSC {IFSC}. Transfer limit {AMOUNT}. Ticket {TICKET}."),
    ("t_code_delivery", "Code {OTP} for your order of {AMOUNT}. Delivery to {LOCATION} - {PIN_CODE} tomorrow."),
    ("t_lease", "Lease signed by {PERSON} and {PERSON2} for a flat in {LOCATION}. Deposit {AMOUNT}, receipt {TXN}."),
    ("t_refund", "Contact {PERSON} at {PHONE} or {UPI} for the refund of {AMOUNT}."),
    ("t_policy", "Policy {ORDER_REF} renewed on {DATE}. Premium {AMOUNT}. Nominee: {PERSON2}."),
]

TEMPLATE_SETS = {"dev": DEV_TEMPLATES, "test": TEST_TEMPLATES}
TEMPLATES = DEV_TEMPLATES  # backwards-compatible name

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
    def __init__(self, seed: int, templates: list[tuple[str, str]] = DEV_TEMPLATES) -> None:
        self.templates = templates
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
        template_id, template = self.rng.choice(self.templates)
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


def generate(n_clean: int, n_noisy: int, seed: int, split: str = "dev") -> list[Example]:
    gen = Generator(seed, TEMPLATE_SETS[split])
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
    p.add_argument("--split", choices=sorted(TEMPLATE_SETS), default="dev")
    p.add_argument("--n-clean", type=int, default=600)
    p.add_argument("--n-noisy", type=int, default=300)
    p.add_argument("--seed", type=int, default=None, help="default: 42 for dev, 1234 for test")
    p.add_argument("--out", type=Path, default=None)
    a = p.parse_args()
    seed = a.seed if a.seed is not None else {"dev": 42, "test": 1234}[a.split]
    out = a.out or Path(f"data/generated/{'dataset' if a.split == 'dev' else 'test'}.jsonl")
    examples = generate(a.n_clean, a.n_noisy, seed, a.split)
    save_jsonl(examples, out)
    n_spans = sum(len(e.spans) for e in examples)
    print(f"Wrote {len(examples)} {a.split} examples ({n_spans} gold PII spans) to {out}")


if __name__ == "__main__":
    main()
