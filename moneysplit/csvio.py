"""Reading who shares a bill out of a file, and writing what each owes back."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass

DANGEROUS_START = ("=", "+", "-", "@", "\t", "\r", "\n")


class FileProblem(Exception):
    """Something about the file itself, said in a sentence for the person."""


@dataclass
class Person:
    line: int
    name: str
    weight: int


def read_people(path: str) -> list[Person]:
    try:
        with io.open(path, encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
    except FileNotFoundError:
        raise FileProblem(f"there is no file at {path}")
    except UnicodeDecodeError:
        raise FileProblem(f"{path} is not text this can read; save it as UTF-8 CSV")
    except OSError as error:
        raise FileProblem(f"{path} could not be opened: {error.strerror}")

    if not rows:
        raise FileProblem(f"{path} is empty")
    header = [cell.strip().lower() for cell in rows[0]]
    for needed in ("name", "weight"):
        if needed not in header:
            raise FileProblem(f"{path} has no column {needed!r}; its columns are {', '.join(repr(c) for c in header)}")
    name_at = header.index("name")
    weight_at = header.index("weight")

    people = []
    for number, cells in enumerate(rows[1:], start=2):
        if not any(cell.strip() for cell in cells):
            continue
        if len(cells) <= max(name_at, weight_at):
            raise FileProblem(f"line {number} has {len(cells)} cells, so it is missing a name or a weight")
        name = cells[name_at].strip()
        if not name:
            raise FileProblem(f"line {number} has no name")
        raw = cells[weight_at].strip() or "1"
        if not raw.isdigit():
            raise FileProblem(f"line {number}: {raw!r} is not a weight; a weight is a whole number of shares")
        people.append(Person(number, name, int(raw)))
    if not people:
        raise FileProblem(f"{path} has a header and no people")
    return people


def safe(cell: str) -> str:
    """Text that came out of the file, made safe for a spreadsheet."""
    if cell.startswith(DANGEROUS_START):
        return "'" + cell
    return cell


def write_report(path: str, rows: list[dict]) -> None:
    fields = ["name", "weight", "share", "piastres", "leftover_piastre"]
    with io.open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: safe(str(row.get(field, ""))) for field in fields})
