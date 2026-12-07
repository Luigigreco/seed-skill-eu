"""Acceptance test for task K3a: seed-eu-deck shows money in the currency of the country pack.

The plan is built by seed-eu-plan (task K2) from its Leashly fixture, turned into GBP with
country uk, or into EUR with country it. The deck then shows only that currency, and its lint
still traces every amount to the seed files. Without a country the deck is unchanged
(tests/test_deck.py)."""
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

deck = load("seed-eu-deck", "deck")
plan = load("seed-eu-plan", "plan")
LEASHLY = os.path.join(REPO, "tests", "fixtures", "seed-eu-plan", "leashly")
NBSP = " "
FILES = ("model.json", "market.json", "competitors.json", "config.json")


def built(cc, cur):
    """A seed folder in a temp dir: the Leashly fixture in `cur`, country `cc`, after plan build."""
    old = os.getcwd()
    tmp = tempfile.mkdtemp()
    try:
        os.chdir(tmp)
        shutil.copytree(LEASHLY, "seed")
        for name in ("config.json", "market.json", "model.json", "plan.json", "competitors.json"):
            p = os.path.join("seed", name)
            with open(p, encoding="utf-8") as fh:
                doc = json.loads(fh.read().replace("$", "").replace("USD", cur))
            if name == "model.json":
                doc["summary"]["country"] = cc
            if name == "market.json":
                doc["country"] = cc
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(doc, fh)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = plan.main(["build", "--today", "2026-12-07"])
        assert code in (0, 1), err.getvalue()
        docs = {}
        for name in ("plan.json",) + FILES:
            with open(os.path.join("seed", name), encoding="utf-8") as fh:
                docs[name] = json.load(fh)
        return docs
    finally:
        os.chdir(old)
        shutil.rmtree(tmp)


def all_text(slides):
    return "\n".join(t for s in slides for t in [s["title"]] + deck.body_texts(s))


class K3aFormat(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(deck.money(1500000), "$1,500,000")
        self.assertEqual(deck.short_money(22800000), "$22.8M")
        self.assertEqual(deck.money(1500000, cc="it"), "1.500.000" + NBSP + "€")
        self.assertEqual(deck.money(2.23, cc="uk"), "£2.23")
        self.assertEqual(deck.short_money(22800000, cc="uk"), "£22.8M")
        self.assertEqual(deck.short_money(22800000, cc="de"), "22.800.000" + NBSP + "€")


class K3aDeck(unittest.TestCase):
    def check(self, cc, cur, symbol):
        docs = built(cc, cur)
        p = docs["plan.json"]
        slides = deck.build_slides(p)
        text = all_text(slides)
        self.assertIn(symbol, text)
        self.assertNotIn("$", text)
        issues = deck.lint(p, slides, {f: docs[f] for f in FILES})
        untraced = [x for x in issues if "in none of" in x]
        self.assertEqual(untraced, [], "amounts the lint cannot trace: %s" % untraced)

    def test_uk_deck_in_pounds(self):
        self.check("uk", "GBP", "£")

    def test_it_deck_in_euro(self):
        self.check("it", "EUR", "€")

    def test_html_in_pounds(self):
        docs = built("uk", "GBP")
        p = docs["plan.json"]
        html = deck.render(p, deck.build_slides(p), deck.brand_of(p, {}))
        self.assertIn("£", html)
        self.assertNotIn("$1", html)


if __name__ == "__main__":
    unittest.main()
