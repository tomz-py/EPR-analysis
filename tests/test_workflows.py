"""Software tests use artificial numerical fixtures, not experimental spectra."""

import csv
from decimal import Decimal
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from epr_workflow import read_spectrum, subtract_rows, process
from calculate_g_values import g_from_field


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def file(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_two_columns_comments_and_decimal_subtraction(self):
        s = read_spectrum(self.file("sample.txt", "# Field_G Intensity\n100 .3\n110 .4\n120 .5\n"))
        b = read_spectrum(self.file("buffer.txt", "100 .1\n110 .1\n120 .2\n"))
        rows = subtract_rows(s, b)
        self.assertEqual([r[5] for r in rows], [Decimal(".2"), Decimal(".3"), Decimal(".3")])

    def test_three_column_csv_and_descending_sweep(self):
        rows = read_spectrum(self.file("sample.csv",
            "index,Field [G],Intensity []\n1,120,.5\n2,110,.4\n3,100,.3\n"))
        self.assertEqual([r[0] for r in rows], [Decimal(100), Decimal(110), Decimal(120)])

    def test_invalid_index_duplicate_and_nonfinite_rejected(self):
        for text in ["1 100 1\n3 110 2\n4 120 3\n",
                     "100 1\n100 2\n120 3\n", "100 1\n110 NaN\n120 3\n"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    read_spectrum(self.file("bad.txt", text))

    def test_placeholder_rejected(self):
        with self.assertRaisesRegex(ValueError, "placeholder"):
            read_spectrum(self.file("template.txt", "# PLACEHOLDER\n"))

    def test_grid_or_length_mismatch_stops_without_truncation(self):
        sample = [(Decimal(x), Decimal(1)) for x in (100, 110, 120)]
        with self.assertRaises(ValueError):
            subtract_rows(sample, sample[:2])
        buffer = [(Decimal(x), Decimal(0)) for x in (100, 111, 120)]
        with self.assertRaisesRegex(ValueError, "Field mismatch"):
            subtract_rows(sample, buffer)

    def test_explicit_tolerance_and_scale(self):
        sample = [(Decimal(x), Decimal(".3")) for x in (100, 110, 120)]
        buffer = [(Decimal(x) + Decimal(".00000004"), Decimal(".1")) for x in (100, 110, 120)]
        rows = subtract_rows(sample, buffer, "2", ".000001")
        self.assertEqual(rows[0][5], Decimal(".1"))
        self.assertNotEqual(rows[0][0], rows[0][1])
        with self.assertRaises(ValueError):
            subtract_rows(sample, buffer, "-1", ".000001")

    def test_mT_export_and_input_files_unchanged(self):
        s = self.file("sample.txt", "10 .3\n11 .4\n12 .5\n")
        b = self.file("buffer.txt", "10 .1\n11 .1\n12 .2\n")
        before = (s.read_bytes(), b.read_bytes())
        result = process(s, b, self.folder / "results", "mT", make_plot=False)
        with result["csv"].open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(Decimal(rows[0]["Field_G"]), Decimal(100))
        self.assertEqual(Decimal(rows[0]["Field_mT"]), Decimal(10))
        self.assertEqual(Decimal(rows[0]["Sample_minus_buffer"]), Decimal(".2"))
        self.assertEqual(before, (s.read_bytes(), b.read_bytes()))
        self.assertTrue(result["metadata"]["csv_verified"])

    def test_refuses_to_overwrite_an_input(self):
        s = self.file("IsdG_sample_minus_buffer.csv", "10 1\n11 2\n12 3\n")
        b = self.file("buffer.txt", "10 0\n11 0\n12 0\n")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            process(s, b, self.folder, "mT", make_plot=False)

    def test_g_conversion_units_and_invalid_values(self):
        a = g_from_field("9.38", "2585.582883", "G")
        b = g_from_field("9.38", "258.5582883", "mT")
        self.assertEqual(a, b)
        expected_si = 6.62607015e-34 * 9.38e9 / (9.2740100657e-24 * 2585.582883e-4)
        self.assertAlmostEqual(float(a), expected_si, places=8)
        for frequency, field in [("0", "100"), ("9.38", "0"), ("NaN", "100")]:
            with self.assertRaises(ValueError):
                g_from_field(frequency, field)


if __name__ == "__main__":
    unittest.main()
