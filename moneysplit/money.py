"""Money as whole piastres, never as a float.

0.1 + 0.2 is not 0.3 in binary floating point, and a bill that is one piastre
short is an argument. Everything here is an integer number of piastres: 100
pounds is 10000 piastres, and no arithmetic in this package ever divides them
into a fraction that is not written down.
"""

from __future__ import annotations

from dataclasses import dataclass

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
PERSIAN = "۰۱۲۳۴۵۶۷۸۹"
TRANSLATION = {ord(character): str(index) for index, character in enumerate(ARABIC_INDIC)}
TRANSLATION.update({ord(character): str(index) for index, character in enumerate(PERSIAN)})

PIASTRES_PER_POUND = 100


class MoneyProblem(Exception):
    """Something about the amount itself, said in a sentence for the person."""


@dataclass(frozen=True)
class Amount:
    piastres: int

    @property
    def pounds(self) -> str:
        return format_piastres(self.piastres)


def parse(text) -> int:
    """Read an amount the way a person writes one, and return whole piastres.

    Accepts 100, 100.5, 100.50, 1,250.50, ١٢٥٠٫٥٠, with or without a currency
    word, and a minus sign for a refund. Refuses anything it cannot read exactly:
    a third decimal place is not rounded, because rounding somebody's money
    without telling them is how the argument starts.
    """
    if text is None:
        raise MoneyProblem("there is no amount")
    cleaned = str(text).translate(TRANSLATION)
    for word in ("EGP", "egp", "LE", "L.E", "ج.م", "جنيه"):
        cleaned = cleaned.replace(word, "")
    cleaned = cleaned.replace("\u066b", ".").replace(",", "").replace("\u00a0", " ").strip()
    if not cleaned:
        raise MoneyProblem("the amount is empty")

    negative = cleaned.startswith("-")
    if negative:
        cleaned = cleaned[1:].strip()
    if cleaned.count(".") > 1:
        raise MoneyProblem(f"{text!r} has more than one decimal point")

    whole, _, fraction = cleaned.partition(".")
    if not whole and not fraction:
        raise MoneyProblem(f"{text!r} is not an amount")
    if whole and not whole.isdigit():
        raise MoneyProblem(f"{text!r} is not an amount: {whole!r} is not a number")
    if fraction and not fraction.isdigit():
        raise MoneyProblem(f"{text!r} is not an amount: {fraction!r} is not a number")
    if len(fraction) > 2:
        raise MoneyProblem(
            f"{text!r} has {len(fraction)} decimal places; money is written to two, "
            f"and this will not round somebody's piastre away"
        )

    piastres = (int(whole or "0") * PIASTRES_PER_POUND) + int((fraction or "0").ljust(2, "0"))
    return -piastres if negative else piastres


def format_piastres(piastres: int) -> str:
    """Write piastres the way a receipt does: 1,250.05, with the sign kept."""
    sign = "-" if piastres < 0 else ""
    value = abs(int(piastres))
    pounds, rest = divmod(value, PIASTRES_PER_POUND)
    return f"{sign}{pounds:,}.{rest:02d}"
