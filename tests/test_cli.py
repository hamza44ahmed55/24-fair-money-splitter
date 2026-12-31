"""The command line: what it prints, what it returns, and the check that it adds up."""

import contextlib
import io
import os
import tempfile
import unittest

from moneysplit import cli


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class SplitTests(unittest.TestCase):
    def test_splitting_between_a_number_of_people(self):
        code, out, _ = run("split", "100", "--among", "3")
        self.assertEqual(code, 0)
        self.assertIn("33.34", out)
        self.assertIn("total", out)
        self.assertIn("100.00", out)

    def test_splitting_by_name_and_weight(self):
        code, out, _ = run("split", "100", "--weights", "Ali=1,Sara=2,Mona=1")
        self.assertEqual(code, 0)
        self.assertIn("50.00", out)

    def test_an_amount_it_cannot_read_exits_one(self):
        code, _, err = run("split", "1.234", "--among", "2")
        self.assertEqual(code, 1)
        self.assertIn("3 decimal places", err)

    def test_no_people_exits_one_with_a_hint(self):
        code, _, err = run("split", "100")
        self.assertEqual(code, 1)
        self.assertIn("--among", err)


class BillTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, "bill.csv")
        with io.open(self.path, "w", encoding="utf-8", newline="") as handle:
            handle.write("name,weight\nAli,1\nSara,2\nMona,1\n")

    def test_a_file_of_people_is_split_and_written_out(self):
        out_path = os.path.join(self.folder, "report.csv")
        code, out, _ = run("bill", self.path, "87.55", "--csv-out", out_path)
        self.assertEqual(code, 0)
        self.assertIn("report written", out)
        with io.open(out_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("Sara,2", text)

    def test_a_file_that_cannot_be_read_exits_two(self):
        code, _, err = run("bill", os.path.join(self.folder, "nope.csv"), "10")
        self.assertEqual(code, 2)
        self.assertIn("could not read the file", err)

    def test_the_shares_it_prints_add_up(self):
        code, out, _ = run("bill", self.path, "100.01")
        self.assertEqual(code, 0)
        self.assertIn("100.01", out)
        self.assertNotIn("this is a bug", out)


if __name__ == "__main__":
    unittest.main()
