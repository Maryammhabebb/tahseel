from decimal import Decimal

import pytest

from app.money import format_egp, to_piasters


def test_to_piasters_exact():
    assert to_piasters("1250000.50") == 125000050


def test_to_piasters_int():
    assert to_piasters(4_000_000) == 400_000_000


def test_to_piasters_decimal():
    assert to_piasters(Decimal("0.01")) == 1


def test_rejects_float():
    pytest.raises(TypeError, to_piasters, 10.5)


def test_rejects_bool():
    pytest.raises(TypeError, to_piasters, True)


def test_rejects_sub_piaster():
    pytest.raises(ValueError, to_piasters, "1.005")


def test_rejects_negative():
    pytest.raises(ValueError, to_piasters, "-1")


def test_format():
    assert format_egp(125000050) == "EGP 1,250,000.50"


def test_format_zero():
    assert format_egp(0) == "EGP 0.00"
