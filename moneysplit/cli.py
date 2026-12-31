"""The command line: split an amount among people, or among the rows of a file."""

from __future__ import annotations

import argparse
import sys

from . import csvio
from .money import MoneyProblem, format_piastres, parse
from .split import SplitProblem, share_text, split


def _weights_from(text: str):
    names, weights = [], []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            name, _, value = part.partition("=")
            name = name.strip()
            value = value.strip()
            if not value.isdigit():
                raise SplitProblem(f"{value!r} is not a weight; a weight is a whole number of shares")
            names.append(name)
            weights.append(int(value))
        else:
            names.append(part)
            weights.append(1)
    return names, weights


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="run_split.py", description="Split money exactly, to the piastre.")
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("split", help="split one amount")
    one.add_argument("amount")
    one.add_argument("--among", type=int, help="split equally between this many people")
    one.add_argument("--names", help="comma separated names")
    one.add_argument("--weights", help="name=shares, comma separated, for people who take more than one share")

    bill = sub.add_parser("bill", help="split an amount among the people in a CSV file")
    bill.add_argument("path")
    bill.add_argument("amount")
    bill.add_argument("--csv-out", dest="csv_out")

    args = parser.parse_args(argv)

    try:
        total = parse(args.amount)
    except MoneyProblem as problem:
        print(f"could not read the amount: {problem}", file=sys.stderr)
        return 1

    try:
        if args.command == "split":
            if args.weights:
                names, weights = _weights_from(args.weights)
            elif args.names:
                names, weights = [n.strip() for n in args.names.split(",") if n.strip()], None
            elif args.among:
                if args.among < 1:
                    raise SplitProblem("there is nobody to split between")
                names, weights = [f"Person {n}" for n in range(1, args.among + 1)], None
            else:
                print("say who shares it: --among 3, --names Ali,Sara, or --weights Ali=1,Sara=2", file=sys.stderr)
                return 1
            shares = split(total, names, weights)
        else:
            people = csvio.read_people(args.path)
            shares = split(total, [p.name for p in people], [p.weight for p in people])
    except SplitProblem as problem:
        print(f"could not split it: {problem}", file=sys.stderr)
        return 1
    except csvio.FileProblem as problem:
        print(f"could not read the file: {problem}", file=sys.stderr)
        return 2

    print(f"{format_piastres(total)} between {len(shares)}:")
    print(share_text(shares))
    total_back = sum(share.piastres for share in shares)
    print(f"  {'total'.ljust(max(len(s.name) for s in shares))}  {format_piastres(total_back):>12}")
    if total_back != total:
        print("  the shares do not add up to the amount: this is a bug", file=sys.stderr)
        return 1

    if args.command == "bill" and args.csv_out:
        csvio.write_report(
            args.csv_out,
            [
                {
                    "name": share.name,
                    "weight": share.weight,
                    "share": share.text,
                    "piastres": share.piastres,
                    "leftover_piastre": "yes" if share.paid_extra else "no",
                }
                for share in shares
            ],
        )
        print(f"report written to {args.csv_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
