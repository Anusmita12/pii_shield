"""Verhoeff checksum, used by Aadhaar-style 12-digit numbers.

The last digit of the number is a check digit computed from the others.
A random 12-digit number passes only 1 time in 10, and the check catches
every single-digit typo and every swap of two neighbouring digits.
"""

from __future__ import annotations

# Multiplication table of the dihedral group D5.
_D = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 2, 3, 4, 0, 6, 7, 8, 9, 5),
    (2, 3, 4, 0, 1, 7, 8, 9, 5, 6),
    (3, 4, 0, 1, 2, 8, 9, 5, 6, 7),
    (4, 0, 1, 2, 3, 9, 5, 6, 7, 8),
    (5, 9, 8, 7, 6, 0, 4, 3, 2, 1),
    (6, 5, 9, 8, 7, 1, 0, 4, 3, 2),
    (7, 6, 5, 9, 8, 2, 1, 0, 4, 3),
    (8, 7, 6, 5, 9, 3, 2, 1, 0, 4),
    (9, 8, 7, 6, 5, 4, 3, 2, 1, 0),
)
# Permutation applied to a digit depending on its position (repeats every 8).
_P = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 5, 7, 6, 2, 8, 3, 0, 9, 4),
    (5, 8, 0, 3, 7, 9, 6, 1, 4, 2),
    (8, 9, 1, 6, 0, 4, 3, 5, 2, 7),
    (9, 4, 5, 3, 1, 2, 8, 7, 0, 6),
    (4, 2, 8, 6, 5, 7, 3, 9, 1, 0),
    (2, 7, 9, 3, 8, 0, 6, 4, 1, 5),
    (7, 0, 4, 6, 9, 1, 3, 2, 5, 8),
)
# Inverse of each element under _D.
_INV = (0, 4, 3, 2, 1, 5, 6, 7, 8, 9)


def _require_digits(number: str) -> None:
    if not number or not number.isascii() or not number.isdigit():
        raise ValueError(f"expected a non-empty string of digits, got {number!r}")


def verhoeff_is_valid(number: str) -> bool:
    """True if the last digit of `number` is the correct Verhoeff check digit."""
    _require_digits(number)
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = _D[c][_P[i % 8][int(ch)]]
    return c == 0


def verhoeff_check_digit(number: str) -> str:
    """The digit to append to `number` so that the result is valid."""
    _require_digits(number)
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = _D[c][_P[(i + 1) % 8][int(ch)]]
    return str(_INV[c])
