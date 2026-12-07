"""Acceptance test for task K1: seed-eu-model reads currency and payroll overhead from the
country pack (eu_core.countries) when the assumptions name a `country`.

Without `country` the model keeps its old output (USD, "$"): tests/test_model.py covers that.
With `country` the currency comes from the pack and money is formatted by eu_core.money
(CLDR 49): uk -> "£", it/de/fr -> "€" after the number. Every pack declares payroll_overhead
value None, so the user must give payroll_overhead_pct; the error names the pack's source."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
from _load import load  # noqa: E402

model = load("seed-eu-model", "model")
EXAMPLE = os.path.join(REPO, "seed-eu-model", "assumptions.example.json")
NBSP, NNBSP = " ", " "


def doc(**over):
    with open(EXAMPLE, encoding="utf-8") as fh:
        d = json.load(fh)
    d.pop("currency", None)
    for c in d.get("cost_per_order", []):
        c["label"] = "per-order cost"
    d.update(over)
    return d


def run(d):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(d, fh)
    out, err = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = model.main(["run", "--assumptions", path])
    finally:
        os.remove(path)
    return code, out.getvalue(), err.getvalue()


class K1(unittest.TestCase):
    def test_money_per_country(self):
        self.assertEqual(model.money(1500000), "$1,500,000")
        self.assertEqual(model.money(1500000, cc="it"), "1.500.000" + NBSP + "€")
        self.assertEqual(model.money(1500000, cc="de"), "1.500.000" + NBSP + "€")
        self.assertEqual(model.money(-1234, cc="fr"), "-1" + NNBSP + "234" + NBSP + "€")
        self.assertEqual(model.money(25, 2, cc="uk"), "£25.00")
        self.assertEqual(model.money(1500000, cc="uk"), "£1,500,000")

    def test_uk_run_shows_pounds(self):
        code, out, err = run(doc(country="uk"))
        self.assertEqual(code, 0, err)
        self.assertIn("GBP", out)
        self.assertIn("£", out)
        self.assertNotIn("$", out)
        self.assertEqual(model.run_model(doc(country="uk"))["summary"]["currency"], "GBP")

    def test_it_run_shows_euro_and_same_numbers(self):
        a = model.run_model(doc(country="it"))
        b = model.run_model(doc())
        self.assertEqual(a["summary"]["currency"], "EUR")
        self.assertEqual(a["summary"]["revenue_y3"], b["summary"]["revenue_y3"])
        code, out, _ = run(doc(country="it"))
        self.assertEqual(code, 0)
        self.assertIn(NBSP + "€", out)
        self.assertNotIn("$", out)

    def test_payroll_overhead_required_with_country(self):
        d = doc(country="de")
        d.pop("payroll_overhead_pct")
        code, _, err = run(d)
        self.assertEqual(code, 2)
        self.assertIn("payroll_overhead_pct", err)
        self.assertIn("https://www.deutsche-rentenversicherung.de/", err)
        self.assertNotIn("Traceback", err)

    def test_bad_country_and_currency_mismatch(self):
        code, _, err = run(doc(country="xx"))
        self.assertEqual(code, 2)
        self.assertIn("xx", err)
        self.assertIn("it", err)
        code, _, err = run(doc(country="uk", currency="EUR"))
        self.assertEqual(code, 2)
        self.assertIn("GBP", err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
