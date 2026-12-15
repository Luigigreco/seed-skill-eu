"""Acceptance test for task I1b: investor source adapters for Italy and Germany.

Only `verificata` rows of docs/sources.md are used. None of the it or de registries has a free
API, so the adapters read the RSS feeds of two verified news sources (feeds checked 2026-12-07,
HTTP 200, application/rss+xml):
  it-news   https://www.economyup.it/feed/     (row "EconomyUp, notizie startup")
  de-htgf   https://www.htgf.de/en/feed/       (row "High-Tech Gruenderfonds, portfolio")
A lead is a headline that reports a round: company, amount in EUR, date, link.
The fixtures in fixtures/I1b/ copy the feeds' shape with fictional companies."""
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
FIXT = os.path.join(HERE, "fixtures", "I1b")


def invsrc():
    return importlib.import_module("invsrc")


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


class I1b(unittest.TestCase):
    def test_headlines(self):
        f = importlib.import_module("invsrc.news").funding_from_title
        self.assertEqual(f("Lumeo Labs raises oversubscribed €27.2 million round"), ("Lumeo Labs", 27200000))
        self.assertEqual(f("Lumeo Optics raises additional €6 million led by Example Ventures"),
                         ("Lumeo Optics", 6000000))
        self.assertEqual(f("Lumeo Labs raccoglie 3,5 milioni di euro per crescere"), ("Lumeo Labs", 3500000))
        self.assertEqual(f("Lumeo Labs sammelt 12 Millionen Euro ein"), ("Lumeo Labs", 12000000))
        self.assertIsNone(f("The Missing Half of Medicine"))
        self.assertIsNone(f("Trend tecnologici 2027: le cinque sfide per le imprese"))

    def test_registry(self):
        s = invsrc()
        self.assertEqual(s.for_country("it"), ["it-news"])
        self.assertEqual(s.for_country("de"), ["de-htgf"])
        self.assertEqual(s.get("it-news").feed, "https://www.economyup.it/feed/")
        self.assertEqual(s.get("de-htgf").feed, "https://www.htgf.de/en/feed/")

    def test_de_offline(self):
        s = invsrc()
        leads = s.get("de-htgf").fetch("", "2026-06-01", "2026-12-07", offline=FIXT)
        self.assertEqual(len(leads), 1)
        x = leads[0]
        s.validate_lead(x)
        self.assertEqual((x["name"], x["amount"], x["currency"], x["date"], x["source"]),
                         ("Lumeo Labs", 27200000, "EUR", "2026-11-18", "de-htgf"))
        self.assertEqual(x["url"], "https://htgf.example/en/lumeo-labs-raises-27-2-million-round/")

    def test_cli_it_and_de(self):
        code, out, err = cli("leads", "--q", "Lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                             "--offline", FIXT, "--json", "--dir", seed_with("it"))
        self.assertEqual(code, 0, err)
        leads = json.loads(out)
        self.assertEqual([(x["name"], x["amount"], x["source"]) for x in leads],
                         [("Lumeo Labs", 3500000, "it-news")])
        code, out, err = cli("leads", "--q", "Lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                             "--offline", FIXT, "--json", "--dir", seed_with("de"))
        self.assertEqual(code, 0, err)
        self.assertEqual(sorted(x["name"] for x in json.loads(out)), ["Lumeo Labs", "Lumeo Optics"])


if __name__ == "__main__":
    unittest.main()
