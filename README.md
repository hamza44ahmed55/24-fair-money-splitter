# تقسيم الفلوس · Fair money splitter

Three people split a 100 pound bill. Each pays 33.33, the waiter counts 99.99,
and the missing piastre starts an argument about who is being cheap. Written the
other way, somebody pays 33.34 and now the tool has decided, silently, that the
extra piastre belongs to whoever happened to be first in a list.

**The idea:** money is a whole number of piastres, so a split is only fair when
the shares add back to the amount exactly and nobody is more than one piastre
from their exact share — and that is a property to be proved over a thousand
random bills, not an example to be tried once. The same split sits inside any
bill-splitting app, shared-flat expense sheet, group trip and restaurant till.

**Live page:** https://hamza44ahmed55.github.io/24-fair-money-splitter/

## What it does

```bash
# one amount, split equally
python3 run_split.py split 100 --among 3

# people who take more than one share
python3 run_split.py split 100 --weights "Ali=1,Sara=2,Mona=1"

# a file of people, with a report you can open in a spreadsheet
python3 run_split.py bill examples/bill-synthetic.csv 87.55 --csv-out report.csv
```

```
100.00 between 3:
  Person 1         33.34  (took a leftover piastre)
  Person 2         33.33
  Person 3         33.33
  total           100.00
```

Exit codes: `0` the split held, `1` the amount or the people could not be read,
`2` the file could not be read.

## The rule, in full

1. **Every share gets its exact floor.** 100 pounds three ways is 3333.33… piastres
   each, so each share starts at 3333 piastres.
2. **The piastres left over go one each to the largest remainders.** One piastre
   is left, and all three remainders are equal, so one person takes it.
3. **A tie is broken by name, then by position.** The extra piastre goes to the
   name that comes first, so the same bill always gives the same answer and the
   order of the list changes nobody's amount.

Every share carries the exact fraction it came from, which is how the page can
mark the person who took the leftover piastre instead of hiding the decision.

## What it accepts, and what it refuses

- **Amounts** written the way people write them: `100`, `100.5`, `1,250.50`,
  `١٢٥٠٫٥٠`, with or without `EGP` or `ج.م`, and a minus sign for a refund.
- **A third decimal place is refused, not rounded.** Rounding somebody's money
  without telling them is how the argument starts.
- **Weights** are whole numbers of shares, so one person can pay for two. A
  negative weight, a blank name, two people with the same name, or every weight
  zero are each refused with the reason.
- **A file is read, never guessed at.** A missing column is named, a row with a
  weight that is not a whole number is refused with its line number, and text that
  came out of the file is written into the report with a leading apostrophe when it
  starts with `=`, `+`, `-` or `@`, so a spreadsheet cannot run it as a formula.

## Why the tests are properties and not examples

An example test says: 100 pounds three ways is 33.34, 33.33, 33.33. It passes,
and it tells you nothing about 87.55 between four people where one takes two
shares.

A property test says: **whatever** the amount, **whatever** the group, the shares
add back to the amount, nobody is more than a piastre from their exact share, the
order of the list changes nobody's answer, a refund splits like the bill upside
down, and nobody with a zero weight pays anything. Then it tries a thousand random
bills with a fixed seed, so a failure is reproducible.

`tests/test_properties.py` runs seven of those over roughly three thousand
generated bills. The properties are what the code is written to hold, and they
cover the cases nobody thought to write down.

```bash
python3 -m unittest discover -s tests -t .     # 48 tests
node tests/test_split_js.js                    # 10 checks on the page's own copy
```

The page carries its own copy of the rules so it runs without the tool, and its
checks include the same properties, so the two cannot drift apart quietly.

## What this is not

It does not read a receipt, work out who ordered what, or settle up between
people afterwards. It takes an amount and a group and gives back shares that add
up, which is the part that has to be exact.

MIT licensed.
