"""The only place money changes form.

Inside Tahseel every amount is an int of piasters (1 EGP = 100 piasters).
Convert into piasters on the way in and format on the way out, nowhere else.
"""

from decimal import Decimal, InvalidOperation

PIASTERS_PER_EGP = 100


def to_piasters(egp: str | int | Decimal) -> int:
    """Convert an EGP amount to whole piasters, exactly or not at all."""
    # bool is a subclass of int, so it must be rejected before the int check.
    if isinstance(egp, bool) or not isinstance(egp, str | int | Decimal):
        raise TypeError(f"amount must be str, int or Decimal, not {type(egp).__name__}")

    try:
        amount = Decimal(egp.strip() if isinstance(egp, str) else egp)
    except InvalidOperation:
        raise ValueError(f"not a number: {egp!r}") from None

    if not amount.is_finite():
        raise ValueError(f"not a finite amount: {egp!r}")
    if amount < 0:
        raise ValueError(f"amount cannot be negative: {egp!r}")

    piasters = amount * PIASTERS_PER_EGP
    if piasters != piasters.to_integral_value():
        raise ValueError(f"amount has fractions of a piaster: {egp!r}")
    return int(piasters)


def format_egp(piasters: int) -> str:
    """Format piasters for people: 125000050 -> 'EGP 1,250,000.50'."""
    if isinstance(piasters, bool) or not isinstance(piasters, int):
        raise TypeError(f"piasters must be int, not {type(piasters).__name__}")

    sign = "-" if piasters < 0 else ""
    pounds, rest = divmod(abs(piasters), PIASTERS_PER_EGP)
    return f"{sign}EGP {pounds:,}.{rest:02d}"
