"""Money formatting for European countries.

Source: CLDR 49, cldr-json package cldr-numbers-full (read 2026-12-07).
it, de: group ".", decimal ",", pattern "#,##0.00 ¤" (U+00A0 before the symbol).
fr: group U+202F (narrow no-break space), decimal ",", same pattern.
uk (en-GB, GBP): group ",", decimal ".", pattern "¤#,##0.00".
Minus sign is U+002D, placed before everything.
Only the standard library is used; the system locale is never consulted.
"""
from decimal import ROUND_HALF_UP, Decimal

NBSP = " "
NNBSP = " "

# Adding a country = adding an entry here.
MONEY_FORMATS = {
    "it": {"group": ".", "decimal": ",", "symbol": "€", "symbol_first": False, "space": NBSP},
    "de": {"group": ".", "decimal": ",", "symbol": "€", "symbol_first": False, "space": NBSP},
    "fr": {"group": NNBSP, "decimal": ",", "symbol": "€", "symbol_first": False, "space": NBSP},
    "uk": {"group": ",", "decimal": ".", "symbol": "£", "symbol_first": True, "space": ""},
}


def format_money(amount, cc: str) -> str:
    """Format `amount` (int, Decimal, numeric str or float) for country `cc`."""
    fmt = MONEY_FORMATS.get(cc)
    if fmt is None:
        raise ValueError(f"unsupported country code: {cc!r}")
    value = Decimal(str(amount)) if isinstance(amount, float) else Decimal(amount)
    if not value.is_finite():
        raise ValueError(f"amount is not a finite number: {amount!r}")
    rounded = abs(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    negative = value < 0 and rounded != 0
    integer, frac = f"{rounded:f}".split(".")
    groups = []
    while len(integer) > 3:
        groups.insert(0, integer[-3:])
        integer = integer[:-3]
    groups.insert(0, integer)
    number = fmt["group"].join(groups) + fmt["decimal"] + frac
    if fmt["symbol_first"]:
        text = fmt["symbol"] + fmt["space"] + number
    else:
        text = number + fmt["space"] + fmt["symbol"]
    return ("-" if negative else "") + text
