"""Acceptance test for task I1c: investor source adapters for France and the UK.

Only `verificata` rows of docs/sources.md are used:
  fr-news  https://www.maddyness.com/feed/  (row "Maddyness, notizie startup e levees de fonds";
           feed checked 2026-12-07, HTTP 200, RSS items)
  uk-ch    Companies House API (row "Companies House API (Developer Hub)"): free key, sent as
           HTTP basic auth user. A lead is an SH01 filing (return of allotment of shares) of a
           company that matches q; the filing has no amount, so amount is None.
Plan rule H2: without a key the uk adapter does not call the network and says so (exit 1).
Fixtures in fixtures/I1c/ copy the shapes with fictional companies."""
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
FIXT = os.path.join(HERE, "fixtures", "I1c")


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


class I1c(unittest.TestCase):
    def test_registry_and_french_headline(self):
        s = invsrc()
        self.assertEqual(s.for_country("fr"), ["fr-news"])
        self.assertEqual(s.for_country("uk"), ["uk-ch"])
        self.assertEqual(s.get("fr-news").feed, "https://www.maddyness.com/feed/")
        f = importlib.import_module("invsrc.news").funding_from_title
        self.assertEqual(f("Lumeo Labs lève 4,2 millions d’euros pour son expansion"), ("Lumeo Labs", 4200000))
        self.assertEqual(f("Lumeo Labs lève 15 millions d'euros"), ("Lumeo Labs", 15000000))

    def test_fr_cli(self):
        code, out, err = cli("leads", "--q", "Lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                             "--offline", FIXT, "--json", "--dir", seed_with("fr"))
        self.assertEqual(code, 0, err)
        self.assertEqual([(x["name"], x["amount"], x["currency"], x["source"]) for x in json.loads(out)],
                         [("Lumeo Labs", 4200000, "EUR", "fr-news")])

    def test_uk_offline(self):
        s = invsrc()
        leads = s.get("uk-ch").fetch("lumeo", "2026-01-01", "2026-12-07", offline=FIXT)
        self.assertEqual(len(leads), 1)
        x = leads[0]
        s.validate_lead(x)
        self.assertEqual((x["name"], x["amount"], x["currency"], x["date"], x["source"]),
                         ("LUMEO LABS LTD", None, "GBP", "2026-09-14", "uk-ch"))
        self.assertTrue(x["url"].startswith(
            "https://find-and-update.company-information.service.gov.uk/company/99000001/filing-history"))

    def test_uk_without_key(self):
        old = os.environ.pop("COMPANIES_HOUSE_API_KEY", None)
        real = inv.urllib.request.urlopen
        inv.urllib.request.urlopen = lambda *a, **k: self.fail("network called without a key")
        try:
            code, out, err = cli("leads", "--q", "lumeo", "--since", "2026-01-01", "--until", "2026-12-07",
                                 "--dir", seed_with("uk"))
        finally:
            inv.urllib.request.urlopen = real
            if old is not None:
                os.environ["COMPANIES_HOUSE_API_KEY"] = old
        self.assertEqual(code, 1)
        self.assertIn("COMPANIES_HOUSE_API_KEY", out + err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
