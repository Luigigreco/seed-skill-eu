"""Acceptance test for task I1d: European sources for seed-eu-investors.

seed-eu-investors/sources_eu.py lists the EU-wide sources, only `verificata` rows of
docs/sources.md: European Investment Fund and European Innovation Council (public funders,
HTML only, so a reference list, not a fetch) and EU-Startups news (RSS feed
https://www.eu-startups.com/feed/, checked 2026-12-07, HTTP 200, items tagged Funding and
"<Country>-Startups"). CDP Venture Capital is `esclusa` and must not appear.
The adapter eu-startups covers the country code "eu"; `leads` adds it to every European pack
(it, de, fr, uk) and keeps only the items tagged with that country. The per-country lists of
I1b and I1c (for_country("it") == ["it-news"], ...) do not change.
Fixtures copy the feed's shape with fictional companies."""
import importlib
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
sys.path.insert(0, os.path.join(REPO, "seed-eu-investors"))
from _load import load  # noqa: E402

inv = load("seed-eu-investors", "investors")
FIXT = os.path.join(HERE, "fixtures", "I1d")
SOURCES = os.path.join(REPO, "docs", "sources.md")


def cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = inv.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def seed_with(cc):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "config.json"), "w", encoding="utf-8") as fh:
        json.dump({"startup": {"name": "Lumeo Labs", "country": cc}}, fh)
    return d


def verified_urls():
    rows = [l.split("|") for l in open(SOURCES, encoding="utf-8") if l.startswith("|")]
    return {r[4].strip() for r in rows if len(r) > 5 and r[3].strip() == "verificata"}


class I1d(unittest.TestCase):
    def test_reference_list(self):
        se = importlib.import_module("sources_eu")
        names = [f["name"] for f in se.PUBLIC_FUNDERS]
        self.assertEqual(len(names), 2)
        self.assertTrue(any("European Investment Fund" in n for n in names))
        self.assertTrue(any("European Innovation Council" in n for n in names))
        ok = verified_urls()
        for f in se.PUBLIC_FUNDERS + se.PRESS:
            self.assertIn(f["url"], ok, f)
        text = open(se.__file__, encoding="utf-8").read().lower()
        self.assertNotIn("cdp", text)
        self.assertNotIn("dealroom", text)
        self.assertNotIn("crunchbase", text)

    def test_headline_cleanup(self):
        f = importlib.import_module("invsrc.news").funding_from_title
        self.assertEqual(f("Turin-based Lumeo Labs raises €6.71 million to scale"), ("Lumeo Labs", 6710000))
        self.assertEqual(f("Italian FinTech startup Lumeo Pay raises €2.5 million led by X"), ("Lumeo Pay", 2500000))
        self.assertEqual(f("With €3 billion at stake, Lumeo Grid raises €1.3 million to modernise"),
                         ("Lumeo Grid", 1300000))
        self.assertEqual(f("Lumeo Bio lands €1.9 million to scale"), ("Lumeo Bio", 1900000))
        self.assertEqual(f("Lumeo Labs raises oversubscribed €27.2 million round"), ("Lumeo Labs", 27200000))

    def test_registry(self):
        s = importlib.import_module("invsrc")
        self.assertEqual(s.for_country("eu"), ["eu-startups"])
        self.assertEqual(s.get("eu-startups").feed, "https://www.eu-startups.com/feed/")
        for cc, own in (("it", ["it-news"]), ("de", ["de-htgf"]), ("fr", ["fr-news"]), ("uk", ["uk-ch"])):
            self.assertEqual(s.for_country(cc), own)

    def test_cli_country_filter(self):
        code, out, err = cli("leads", "--q", "Lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                             "--offline", FIXT, "--json", "--dir", seed_with("it"))
        self.assertEqual(code, 0, err)
        got = sorted((x["name"], x["amount"], x["source"]) for x in json.loads(out))
        self.assertEqual(got, [("Lumeo Labs", 6710000, "eu-startups"), ("Lumeo Pay", 2500000, "eu-startups")])
        code, out, err = cli("leads", "--q", "Lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                             "--offline", FIXT, "--json", "--dir", seed_with("de"))
        self.assertEqual(code, 0, err)
        self.assertEqual([x["name"] for x in json.loads(out)], ["Lumeo Bio"])


if __name__ == "__main__":
    unittest.main()
