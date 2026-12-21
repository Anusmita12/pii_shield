"""Synthetic raw values (digits/letters only) and how they get written out.

Every value here is randomly generated test data and is not linked to any
real person. Emails use the reserved example.com/.org/.net domains.

Each entity has CLEAN formats (the ones the step 2 regexes were designed
for) and NOISY formats (realistic ways people write them that the regexes
were NOT designed for). Evaluating both stops us fooling ourselves.
"""

from __future__ import annotations

import random
import re
import string
from typing import Callable

from indiapii_shield.detectors.checksums import verhoeff_check_digit

# --- raw values -----------------------------------------------------------

def aadhaar(rng: random.Random) -> str:
    body = str(rng.randint(2, 9)) + "".join(rng.choices(string.digits, k=10))
    return body + verhoeff_check_digit(body)


def pan(rng: random.Random, surname: str) -> str:
    first = surname[:1].upper()
    if not ("A" <= first <= "Z"):
        first = rng.choice(string.ascii_uppercase)
    # 4th letter P = individual; 5th letter = first letter of surname.
    return (
        "".join(rng.choices(string.ascii_uppercase, k=3))
        + "P"
        + first
        + "".join(rng.choices(string.digits, k=4))
        + rng.choice(string.ascii_uppercase)
    )


def mobile(rng: random.Random) -> str:
    return rng.choice("6789") + "".join(rng.choices(string.digits, k=9))


KNOWN_HANDLES = ["okaxis", "oksbi", "okhdfcbank", "okicici", "ybl", "paytm", "ibl", "axl"]
# Plausible handles that are NOT in the detector's known list.
OTHER_HANDLES = ["fbl", "jupiteraxis", "waicici", "freecharge"]


def _ascii_lower(name: str) -> str:
    """'D’Alia' -> 'dalia': names can contain characters email/UPI IDs cannot."""
    return re.sub(r"[^a-z]", "", name.lower()) or "user"


def upi(rng: random.Random, first: str) -> str:
    local = _ascii_lower(first) + rng.choice(["", ".", "_"]) + str(rng.randint(1, 999))
    handle = rng.choice(KNOWN_HANDLES) if rng.random() < 0.8 else rng.choice(OTHER_HANDLES)
    return f"{local}@{handle}"


BANK_CODES = ["SBIN", "HDFC", "ICIC", "UTIB", "PUNB", "KKBK", "BARB", "CNRB"]


def ifsc(rng: random.Random) -> str:
    return rng.choice(BANK_CODES) + "0" + "".join(rng.choices(string.digits, k=6))


def email(rng: random.Random, first: str, last: str) -> str:
    sep = rng.choice([".", "_", ""])
    domain = rng.choice(["example.com", "example.org", "example.net"])
    return f"{_ascii_lower(first)}{sep}{_ascii_lower(last)}{rng.randint(1, 99)}@{domain}"


def pin_code(rng: random.Random) -> str:
    return str(rng.randint(110000, 855999))  # first digit 1-8, as real PIN codes


# --- formats: raw value -> written text -----------------------------------
Formatter = Callable[[str], str]

FORMATS: dict[str, dict[str, dict[str, Formatter]]] = {
    "AADHAAR": {
        "clean": {
            "solid": lambda v: v,
            "space": lambda v: f"{v[:4]} {v[4:8]} {v[8:]}",
            "hyphen": lambda v: f"{v[:4]}-{v[4:8]}-{v[8:]}",
        },
        "noisy": {
            "dots": lambda v: f"{v[:4]}.{v[4:8]}.{v[8:]}",
            "mixed_sep": lambda v: f"{v[:4]} {v[4:8]}-{v[8:]}",
            "double_space": lambda v: f"{v[:4]}  {v[4:8]}  {v[8:]}",
            "line_break": lambda v: f"{v[:4]} {v[4:8]}\n{v[8:]}",
        },
    },
    "PHONE": {
        "clean": {
            "solid": lambda v: v,
            "5_5": lambda v: f"{v[:5]} {v[5:]}",
            "plus91_5_5": lambda v: f"+91 {v[:5]} {v[5:]}",
            "plus91_solid": lambda v: f"+91{v}",
            "plus91_hyphen": lambda v: f"+91-{v}",
            "zero_prefix": lambda v: f"0{v}",
            "3_3_4": lambda v: f"{v[:3]} {v[3:6]} {v[6:]}",
        },
        "noisy": {
            "paren_plus91": lambda v: f"(+91) {v[:5]} {v[5:]}",
            "pairs": lambda v: f"+91 {v[:2]} {v[2:4]} {v[4:6]} {v[6:8]} {v[8:]}",
            "dot_5_5": lambda v: f"{v[:5]}.{v[5:]}",
            "line_break": lambda v: f"+91 {v[:5]}\n{v[5:]}",
        },
    },
    "PAN": {
        "clean": {"upper": lambda v: v},
        "noisy": {
            "spaced": lambda v: f"{v[:5]} {v[5:9]} {v[9]}",
            "hyphen": lambda v: f"{v[:5]}-{v[5:9]}-{v[9]}",
        },
    },
    "UPI": {
        "clean": {"plain": lambda v: v},
        "noisy": {
            "spaced_at": lambda v: v.replace("@", " @ "),
            "bracket_at": lambda v: v.replace("@", "[at]"),
        },
    },
    "IFSC": {
        "clean": {"upper": lambda v: v},
        "noisy": {
            "spaced": lambda v: f"{v[:4]} {v[4:]}",
            "hyphen": lambda v: f"{v[:4]}-{v[4:]}",
        },
    },
    "EMAIL": {
        "clean": {"plain": lambda v: v},
        "noisy": {
            "bracket_at": lambda v: v.replace("@", "[at]"),
            "words": lambda v: v.replace("@", " at ").replace(".", " dot "),
        },
    },
    "PIN_CODE": {
        "clean": {"solid": lambda v: v, "space": lambda v: f"{v[:3]} {v[3:]}"},
        "noisy": {"hyphen": lambda v: f"{v[:3]}-{v[3:]}", "dot": lambda v: f"{v[:3]}.{v[3:]}"},
    },
    "PERSON": {
        "clean": {"title": lambda v: v},
        "noisy": {"lower": lambda v: v.lower(), "upper": lambda v: v.upper()},
    },
    "LOCATION": {
        "clean": {"title": lambda v: v},
        "noisy": {"lower": lambda v: v.lower(), "upper": lambda v: v.upper()},
    },
}


# --- distractors: realistic non-PII that looks like PII --------------------

def distractor(kind: str, rng: random.Random) -> str:
    if kind == "ORDER_REF":  # a random 12-digit reference number (NOT forced to fail Verhoeff)
        return str(rng.randint(2, 9)) + "".join(rng.choices(string.digits, k=11))
    if kind == "OTP":
        return str(rng.randint(100000, 999999))
    if kind == "AMOUNT":
        n = rng.choice([450, 1200, 4500, 12000, 25000, 450000, 125000])
        return rng.choice([f"₹{n:,}", f"Rs. {n:,}", f"₹{n}", f"INR {n}"])
    if kind == "DATE":
        d, m = rng.randint(1, 28), rng.randint(1, 12)
        return rng.choice([f"{d:02d}/{m:02d}/2026", f"{d} {['Jan','Mar','Jun','Sep','Dec'][m % 5]} 2026"])
    if kind == "TXN":
        return "TXN" + "".join(rng.choices(string.digits, k=8))
    if kind == "TICKET":
        return f"#{rng.randint(10000, 99999)}"
    raise ValueError(f"unknown distractor kind: {kind}")


DISTRACTOR_KINDS = frozenset({"ORDER_REF", "OTP", "AMOUNT", "DATE", "TXN", "TICKET"})
