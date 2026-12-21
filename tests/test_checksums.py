import pytest

from indiapii_shield.detectors.checksums import verhoeff_check_digit, verhoeff_is_valid


def test_textbook_example():
    # Standard published Verhoeff example: the check digit for 236 is 3.
    assert verhoeff_check_digit("236") == "3"
    assert verhoeff_is_valid("2363")


def test_generated_number_is_valid():
    body = "23456789012"  # synthetic
    assert verhoeff_is_valid(body + verhoeff_check_digit(body))


def test_every_wrong_check_digit_fails():
    body = "23456789012"
    good = verhoeff_check_digit(body)
    for d in "0123456789":
        assert verhoeff_is_valid(body + d) == (d == good)


def test_catches_single_digit_typo_and_adjacent_swap():
    body = "98765432101"
    number = body + verhoeff_check_digit(body)
    typo = number[:3] + str((int(number[3]) + 1) % 10) + number[4:]
    swap = number[:5] + number[6] + number[5] + number[7:]
    assert not verhoeff_is_valid(typo)
    assert not verhoeff_is_valid(swap)


@pytest.mark.parametrize("bad", ["", "12a4", "12 34", "١٢٣"])
def test_rejects_non_digit_input(bad):
    with pytest.raises(ValueError):
        verhoeff_is_valid(bad)
