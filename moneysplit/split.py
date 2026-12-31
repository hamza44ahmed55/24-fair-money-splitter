"""Dividing an amount so that nothing is lost, invented or decided by luck.

The rule is the largest remainder method, in whole piastres:

1. every share gets its exact floor;
2. the piastres left over go one each to the people with the largest fractions;
3. a tie is broken by name, then by the order given, so the answer does not
   depend on the order of the list and the same bill always gives the same
   answer.

That is the whole idea: a split is exact when the shares add back to the total,
and fair when nobody is more than one piastre from their exact share.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from .money import format_piastres


class SplitProblem(Exception):
    """Something about the people or the weights, said in a sentence."""


@dataclass(frozen=True)
class Share:
    name: str
    weight: int
    piastres: int
    exact: Fraction

    @property
    def text(self) -> str:
        return format_piastres(self.piastres)

    paid_extra: bool = False


def split(total: int, names: list[str], weights: list[int] | None = None) -> list[Share]:
    """Split `total` piastres among `names`, in proportion to `weights`."""
    if isinstance(total, bool) or not isinstance(total, int):
        raise SplitProblem("the total must be whole piastres, not a fraction of one")
    if not names:
        raise SplitProblem("there is nobody to split between")
    names = [str(name) for name in names]
    if any(not name.strip() for name in names):
        raise SplitProblem("every person needs a name")
    if len(set(names)) != len(names):
        raise SplitProblem("two people have the same name, so the answer would be ambiguous")

    if weights is None:
        weights = [1] * len(names)
    if len(weights) != len(names):
        raise SplitProblem(f"{len(names)} people but {len(weights)} weights")
    for weight in weights:
        if isinstance(weight, bool) or not isinstance(weight, int) or weight < 0:
            raise SplitProblem("a weight is how many shares somebody takes, so it is a whole number and not negative")
    if sum(weights) == 0:
        raise SplitProblem("every weight is zero, so there is no fair way to divide this")

    sign = -1 if total < 0 else 1
    amount = abs(total)
    pool = sum(weights)

    exact = [Fraction(amount * weight, pool) for weight in weights]
    floors = [int(value) for value in exact]
    left = amount - sum(floors)

    order = sorted(
        range(len(names)),
        key=lambda index: (-(exact[index] - floors[index]), str(names[index]), index),
    )
    for index in order[:left]:
        floors[index] += 1

    took_extra = [floors[index] > int(exact[index]) for index in range(len(names))]
    return [
        Share(
            name=str(names[index]),
            weight=weights[index],
            piastres=sign * floors[index],
            exact=sign * exact[index],
            paid_extra=took_extra[index],
        )
        for index in range(len(names))
    ]


def share_text(shares: list[Share]) -> str:
    """The line a person reads: who pays what, and who took the odd piastre."""
    if not shares:
        return ""
    width = max(len(share.name) for share in shares)
    lines = []
    for share in shares:
        extra = "  (took a leftover piastre)" if share.paid_extra else ""
        lines.append(f"  {share.name.ljust(width)}  {share.text:>12}{extra}")
    return "\n".join(lines)
