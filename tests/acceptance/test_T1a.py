"""Acceptance test for task T1a: seed-eu-terms works through an instrument engine.

An instrument has an id, a label, a kind and the country it belongs to (None for a generic one).
The post-money SAFE becomes the generic instrument "safe-post-us", labelled
"post-money SAFE (US form)": no country pack owns it. Its math does not change: the golden
outputs in fixtures/T1a/golden.json were recorded from terms.py at 5ebc354, before the change,
and every command must print them byte for byte, with or without --instrument safe-post-us.
T1b adds the country instruments from the packs."""
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
from _load import load  # noqa: E402

terms = load("seed-eu-terms", "terms")
GOLDEN = json.load(open(os.path.join(HERE, "fixtures", "T1a", "golden.json"), encoding="utf-8"))


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = terms.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def with_instrument(argv):
    return argv[:1] + ["--instrument", "safe-post-us"] + argv[1:]


class T1a(unittest.TestCase):
    def test_registry(self):
        ins = terms.get_instrument("safe-post-us")
        self.assertEqual(ins.label, "post-money SAFE (US form)")
        self.assertEqual(ins.kind, "convertible")
        self.assertIsNone(ins.country)
        self.assertIn("safe-post-us", [i.id for i in terms.instruments()])
        with self.assertRaises(KeyError):
            terms.get_instrument("nope")

    def test_ownership_500k_at_10m(self):
        ins = terms.get_instrument("safe-post-us")
        self.assertEqual(ins.ownership(Fraction(500000), Fraction(10000000)), Fraction(1, 20))
        code, out, _ = run(GOLDEN["safe_basic"]["argv"])
        self.assertEqual(code, 0)
        self.assertIn("5.00%", out)

    def test_golden_unchanged(self):
        for k, g in GOLDEN.items():
            code, out, err = run(g["argv"])
            self.assertEqual((code, out), (g["code"], g["out"]), k)

    def test_golden_with_instrument_flag(self):
        for k, g in GOLDEN.items():
            code, out, err = run(with_instrument(g["argv"]))
            self.assertEqual((code, out), (g["code"], g["out"]), k)

    def test_unknown_instrument(self):
        code, out, err = run(["safe", "--instrument", "nope", "--investment", "500k", "--cap", "10m"])
        self.assertEqual(code, 2)
        self.assertIn("safe-post-us", out + err)
        self.assertNotIn("Traceback", err)

    def test_instruments_command(self):
        code, out, _ = run(["instruments", "--json"])
        self.assertEqual(code, 0)
        rows = json.loads(out)
        want = {"id": "safe-post-us", "label": "post-money SAFE (US form)", "kind": "convertible", "country": None}
        self.assertIn(want, [{k: r.get(k) for k in want} for r in rows])  # T1b adds fields to each row
        code, out, _ = run(["instruments"])
        self.assertEqual(code, 0)
        self.assertIn("post-money SAFE (US form)", out)


if __name__ == "__main__":
    unittest.main()
