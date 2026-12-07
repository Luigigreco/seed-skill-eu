"""Acceptance test for task K2: seed-eu-market and seed-eu-plan show money in the currency of the
country pack. Without a country both keep their old output ("$", "EUR 1,500,000").

Full amounts use eu_core.money (CLDR 49). Compact amounts (17.04B, 22.8M) keep the K/M/B/T
suffix only for uk, whose en-GB pattern puts the symbol first like en-US; for it, de and fr the
compact forms are not verified here, so the amount is written in full."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
from _load import load  # noqa: E402

market = load("seed-eu-market", "market")
plan = load("seed-eu-plan", "plan")
LEASHLY = os.path.join(REPO, "tests", "fixtures", "seed-eu-plan", "leashly")
NBSP, NNBSP = " ", " "


def call(mod, argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = mod.main(argv)
    return code, out.getvalue(), err.getvalue()


class InTmp(unittest.TestCase):
    def setUp(self):
        self.old = os.getcwd()
        self.tmp = tempfile.mkdtemp()
        os.chdir(self.tmp)

    def tearDown(self):
        os.chdir(self.old)
        shutil.rmtree(self.tmp)


class K2Format(unittest.TestCase):
    def test_market_formats(self):
        self.assertEqual(market.money_text(1500000), "$1,500,000")
        self.assertEqual(market.money_text(1500000, "EUR"), "EUR 1,500,000")
        self.assertEqual(market.money_text(1500000, "EUR", cc="it"), "1.500.000" + NBSP + "€")
        self.assertEqual(market.money_text(1500000, "GBP", cc="uk"), "£1,500,000")
        self.assertEqual(market.big(17040000000), "$17.04B")
        self.assertEqual(market.big(17040000000, "GBP", cc="uk"), "£17.04B")
        self.assertEqual(market.big(17040000000, "EUR", cc="de"), "17.040.000.000" + NBSP + "€")

    def test_plan_formats(self):
        self.assertEqual(plan.money(1500000), "$1,500,000")
        self.assertEqual(plan.money(1500000, cc="fr"), "1" + NNBSP + "500" + NNBSP + "000" + NBSP + "€")
        self.assertEqual(plan.money(2.23, cc="uk"), "£2.23")
        self.assertEqual(plan.short_money(22800000), "$22.8M")
        self.assertEqual(plan.short_money(22800000, cc="uk"), "£22.8M")
        self.assertEqual(plan.short_money(22800000, cc="it"), "22.800.000" + NBSP + "€")


class K2Market(InTmp):
    ARGS = ["top-down", "--population", "1000000", "--population-source", "assumption: fixed value for this test",
            "--share", "10%", "--share-source", "assumption: fixed value for this test", "--spend", "1200",
            "--spend-source", "assumption: fixed value for this test", "--today", "2026-12-07"]

    def test_country_sets_currency(self):
        code, out, err = call(market, self.ARGS + ["--country", "uk", "--write"])
        self.assertEqual(code, 0, err)
        self.assertIn("£", out)
        self.assertNotIn("$", out)
        with open(os.path.join("seed", "market.json"), encoding="utf-8") as fh:
            doc = json.load(fh)
        self.assertEqual((doc["currency"], doc["country"]), ("GBP", "uk"))

    def test_country_mismatch(self):
        code, _, err = call(market, self.ARGS + ["--country", "uk", "--currency", "EUR"])
        self.assertEqual(code, 2)
        self.assertIn("GBP", err)
        code, _, err = call(market, self.ARGS + ["--country", "xx"])
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)


class K2Plan(InTmp):
    def test_build_in_pounds(self):
        shutil.copytree(LEASHLY, "seed")
        for name in ("config.json", "market.json", "model.json", "plan.json", "competitors.json"):
            p = os.path.join("seed", name)
            with open(p, encoding="utf-8") as fh:
                text = fh.read().replace("$", "").replace("USD", "GBP")
            doc = json.loads(text)
            if name == "model.json":
                doc["summary"]["country"] = "uk"
            if name == "market.json":
                doc["country"] = "uk"
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(doc, fh)
        code, out, err = call(plan, ["build", "--today", "2026-12-07"])
        self.assertIn(code, (0, 1), err)
        with open(os.path.join("seed", "plan.md"), encoding="utf-8") as fh:
            md = fh.read()
        self.assertIn("£", md)
        self.assertNotIn("$", md)
        self.assertNotIn("$", out)


if __name__ == "__main__":
    unittest.main()
