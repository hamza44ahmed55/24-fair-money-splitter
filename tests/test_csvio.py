"""Who shares the bill, out of a file, and what goes back into a report."""

import io
import os
import tempfile
import unittest

from moneysplit import csvio


class ReadPeopleTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def write(self, text, name="bill.csv"):
        path = os.path.join(self.folder, name)
        with io.open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return path

    def test_names_and_weights_are_read_with_their_line_numbers(self):
        path = self.write("name,weight\nAli,1\nSara,2\n")
        people = csvio.read_people(path)
        self.assertEqual([(p.line, p.name, p.weight) for p in people], [(2, "Ali", 1), (3, "Sara", 2)])

    def test_a_blank_weight_counts_as_one_share(self):
        path = self.write("name,weight\nAli,\n")
        self.assertEqual(csvio.read_people(path)[0].weight, 1)

    def test_a_missing_column_is_named(self):
        path = self.write("name,shares\nAli,1\n")
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_people(path)
        self.assertIn("no column 'weight'", str(caught.exception))

    def test_a_weight_that_is_not_a_whole_number_is_refused_with_its_line(self):
        path = self.write("name,weight\nAli,1\nSara,two\n")
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_people(path)
        self.assertIn("line 3", str(caught.exception))

    def test_a_row_with_no_name_is_refused(self):
        path = self.write("name,weight\n,1\n")
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_people(path)
        self.assertIn("line 2", str(caught.exception))

    def test_a_missing_file_is_a_sentence_not_a_traceback(self):
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_people(os.path.join(self.folder, "nope.csv"))
        self.assertIn("no file", str(caught.exception))


class ReportTests(unittest.TestCase):
    def test_text_from_the_file_cannot_become_a_spreadsheet_formula(self):
        self.assertEqual(csvio.safe("=1+1"), "'=1+1")
        self.assertEqual(csvio.safe("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(csvio.safe("Ali"), "Ali")

    def test_the_report_has_the_columns_it_promises(self):
        folder = tempfile.mkdtemp()
        out = os.path.join(folder, "report.csv")
        csvio.write_report(out, [{"name": "Ali", "weight": 1, "share": "33.34", "piastres": 3334, "leftover_piastre": "yes"}])
        with io.open(out, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("name,weight,share,piastres,leftover_piastre", text)
        self.assertIn("Ali,1,33.34,3334,yes", text)


if __name__ == "__main__":
    unittest.main()
