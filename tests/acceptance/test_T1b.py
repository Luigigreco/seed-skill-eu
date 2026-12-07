"""Acceptance test for task T1b: seed-eu-terms reads the country instruments from the packs.

Each entry of COUNTRY.instruments in seed-eu-core becomes an Instrument with id "<cc>-<entry id>",
label = the entry name, country = cc, and source, summary, paragraphs, contractual copied as they
are. No pack gives conversion math, so a country instrument is descriptive: the engine refuses to
run safe or round with it (exit 2) and says the terms are set by the contract. Nothing is invented.
Kinds, read from the names: convertible (convertible_shareholder_loan, wandeldarlehen),
advance-subscription (asa), equity (equity_increase_premium, gmbh_capital_increase,
quota_categories), hybrid (sfp). The fr pack has no verified instrument yet: the list is empty.
The generic safe-post-us of T1a stays and keeps country None."""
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

terms = load("seed-eu-terms", "terms")
NORMATTIVA_26 = "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legge:2012-10-18;179~art26"


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = terms.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def ids(cc):
    return [i.id for i in terms.instruments(country=cc)]


class T1b(unittest.TestCase):
    def test_it(self):
        self.assertEqual(ids("it"), ["it-convertible_shareholder_loan", "it-equity_increase_premium",
                                     "it-quota_categories", "it-sfp"])

    def test_de_and_kinds(self):
        self.assertEqual(ids("de"), ["de-gmbh_capital_increase", "de-wandeldarlehen"])
        self.assertEqual(terms.get_instrument("de-wandeldarlehen").kind, "convertible")
        self.assertEqual(terms.get_instrument("de-gmbh_capital_increase").kind, "equity")
        self.assertEqual(terms.get_instrument("it-sfp").kind, "hybrid")
        self.assertEqual(terms.get_instrument("uk-asa").kind, "advance-subscription")

    def test_fr_empty(self):
        self.assertEqual(ids("fr"), [])
        code, out, err = run(["instruments", "--country", "fr"])
        self.assertEqual(code, 0, err)
        self.assertIn("no instrument", out.lower())
        self.assertIn("safe-post-us", out)

    def test_uk_asa(self):
        asa = terms.get_instrument("uk-asa")
        self.assertEqual(asa.country, "uk")
        self.assertEqual(asa.label, "Advance Subscription Agreement (ASA)")
        self.assertEqual(asa.longstop_max_months, 6)
        self.assertTrue(asa.source.startswith("https://www.gov.uk/hmrc-internal-manuals/"))

    def test_sources_copied(self):
        sfp = terms.get_instrument("it-sfp")
        self.assertEqual((sfp.source, tuple(sfp.paragraphs)), (NORMATTIVA_26, (7,)))
        loan = terms.get_instrument("it-convertible_shareholder_loan")
        self.assertIsNone(loan.source)
        self.assertTrue(loan.contractual)

    def test_cli_json(self):
        code, out, err = run(["instruments", "--country", "it", "--json"])
        self.assertEqual(code, 0, err)
        rows = json.loads(out)
        self.assertEqual([r["id"] for r in rows], ids("it"))
        for r in rows:
            for k in ("id", "label", "kind", "country", "source", "summary"):
                self.assertIn(k, r)
            self.assertEqual(r["country"], "it")

    def test_no_math_for_country_instruments(self):
        for iid in ("it-sfp", "de-wandeldarlehen", "uk-asa"):
            code, out, err = run(["safe", "--instrument", iid, "--investment", "500k", "--cap", "10m"])
            self.assertEqual(code, 2, iid)
            self.assertIn("contract", (out + err).lower())
            self.assertNotIn("Traceback", err)
        code, out, _ = run(["safe", "--investment", "500k", "--cap", "10m"])
        self.assertEqual(code, 0)
        self.assertIn("5.00%", out)

    def test_country_from_config(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "config.json"), "w", encoding="utf-8") as fh:
            json.dump({"startup": {"name": "Lumeo Labs", "country": "uk"}}, fh)
        code, out, err = run(["instruments", "--dir", d, "--json"])
        self.assertEqual(code, 0, err)
        self.assertEqual([r["id"] for r in json.loads(out) if r["country"]], ["uk-asa"])


if __name__ == "__main__":
    unittest.main()
