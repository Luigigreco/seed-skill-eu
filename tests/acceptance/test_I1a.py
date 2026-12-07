"""Acceptance test for task I1a: seed-eu-investors gets a source adapter interface.

Sources live in the package seed-eu-investors/invsrc/. Each adapter has a name, the countries it
covers and fetch(q, since, until, offline=None), which returns leads in one shape:
{name, amount, currency, date, url, source}; url is https, date YYYY-MM-DD or None.
SEC EDGAR becomes one adapter, "edgar", for "us" only: it is used only when asked for with
--source edgar, never for a European country. Every fetch takes --offline DIR.
The old `formd` command is unchanged (tests/test_investors.py)."""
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
EDGAR = os.path.join(REPO, "tests", "fixtures", "seed-eu-investors")
GOOD = {"name": "Muttmile Labs", "amount": 2000000, "currency": "USD", "date": "2026-03-02",
        "url": "https://www.sec.gov/Archives/edgar/data/9990001/x-index.htm", "source": "edgar"}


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


class I1a(unittest.TestCase):
    def test_registry(self):
        s = invsrc()
        self.assertEqual(tuple(s.get("edgar").countries), ("us",))
        self.assertEqual(s.for_country("us"), ["edgar"])
        for cc in ("it", "de", "fr", "uk"):
            self.assertNotIn("edgar", s.for_country(cc))
        with self.assertRaises(KeyError):
            s.get("nope")

    def test_lead_shape(self):
        s = invsrc()
        s.validate_lead(dict(GOOD))
        s.validate_lead(dict(GOOD, amount=None, date=None))
        for bad in (dict(GOOD, url="http://x.example/a"), dict(GOOD, url=""),
                    {k: v for k, v in GOOD.items() if k != "source"}, dict(GOOD, date="02/03/2026"),
                    dict(GOOD, currency="dollars")):
            with self.assertRaises(ValueError):
                s.validate_lead(bad)

    def test_edgar_adapter_offline(self):
        s = invsrc()
        leads = s.get("edgar").fetch("pet care", "2025-01-01", "2026-10-26", offline=EDGAR)
        self.assertTrue(leads)
        for x in leads:
            s.validate_lead(x)
            self.assertEqual((x["source"], x["currency"]), ("edgar", "USD"))

    def test_no_edgar_for_europe(self):
        code, out, err = cli("leads", "--q", "pet care", "--since", "2025-01-01", "--until", "2026-10-26",
                             "--offline", EDGAR, "--dir", seed_with("it"))
        self.assertEqual(code, 1)  # no it lead in the EDGAR fixture folder
        self.assertNotIn("EDGAR", out + err)
        self.assertNotIn("edgar", invsrc().for_country("it"))
        self.assertNotIn("Traceback", err)

    def test_leads_cli_with_edgar(self):
        code, out, err = cli("leads", "--source", "edgar", "--q", "pet care", "--since", "2025-01-01",
                             "--until", "2026-10-26", "--offline", EDGAR, "--json", "--dir", seed_with("us"))
        self.assertEqual(code, 0, err)
        leads = json.loads(out)
        self.assertTrue(leads)
        self.assertTrue(all(x["source"] == "edgar" for x in leads))
        code, _, err = cli("leads", "--source", "nope", "--q", "x", "--since", "2025-01-01", "--offline", EDGAR)
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
