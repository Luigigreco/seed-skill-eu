"""Acceptance test for task PFR: the French country pack eu_core/countries/fr.py.

Every legal source must be a `verificata` row of docs/norms.md (task N1FR) or docs/sources.md
(task A1). IR-PME values come from BOFiP BOI-IR-RICI-90-20-10 (version of 2026-08-27): 18% rate
(par. 160), annual cap EUR 50 000 single / EUR 100 000 joint filing (par. 110), excess carried
over the four following years. BSA AIR and Code de commerce L228-91 are `esclusa` in N1FR, so the
pack lists no French instrument. URSSAF did not answer the sandbox: the payroll reference is
service-public, value None."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core import rules  # noqa: E402
from eu_core.countries import Country, available, load  # noqa: E402

BOFIP = ("https://bofip.impots.gouv.fr/bofip/4379-PGP.html/"
         "identifiant%3DBOI-IR-RICI-90-20-10-20260827")
CNIL = "https://www.cnil.fr/fr/la-prospection-commerciale-par-courrier-electronique"
API = "https://recherche-entreprises.api.gouv.fr/search?q=bpifrance"


def rows(status):
    urls = set()
    for name in ("norms.md", "sources.md"):
        with open(os.path.join(REPO, "docs", name), encoding="utf-8") as fh:
            for line in fh:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 4 and cells[2] == status:
                    urls.add(cells[3])
    return urls


def sources(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "source" and isinstance(v, str):
                yield v
            else:
                yield from sources(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from sources(v)


class PFR(unittest.TestCase):
    def setUp(self):
        self.c = load("fr")

    def test_identity_and_registry(self):
        self.assertIsInstance(self.c, Country)
        self.assertEqual((self.c.code, self.c.currency, self.c.tz, self.c.language),
                         ("fr", "EUR", "Europe/Paris", "fr"))
        self.assertIn("fr", available())
        self.assertEqual(self.c.registry["source"], API)
        self.assertTrue(self.c.registry["free_search"])
        self.assertTrue(self.c.registry["api"])

    def test_no_instrument_from_excluded_rows(self):
        self.assertEqual(tuple(self.c.instruments), ())

    def test_ir_pme(self):
        (t,) = [t for t in self.c.tax_incentives if t["id"] == "ir_pme_reduction"]
        self.assertEqual(t["source"], BOFIP)
        self.assertEqual({k: t[k] for k in ("rate_pct", "annual_cap_single_eur",
                                            "annual_cap_joint_eur", "carry_forward_years")},
                         {"rate_pct": 18, "annual_cap_single_eur": 50000,
                          "annual_cap_joint_eur": 100000, "carry_forward_years": 4})

    def test_email_privacy(self):
        e = self.c.email_privacy
        self.assertEqual(e["rules"], ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"])
        for i in e["rules"]:
            rules.get(i)
        law = e["national_law"]
        self.assertEqual(law["source"], CNIL)
        self.assertTrue(law["b2c_prior_consent"])
        self.assertTrue(law["b2b_opt_out"])

    def test_payroll_and_sources(self):
        p = self.c.payroll_overhead
        self.assertIsNone(p["value"])
        self.assertEqual(p["source"], "https://entreprendre.service-public.gouv.fr/")
        found = set(sources([self.c.registry, list(self.c.instruments),
                             list(self.c.tax_incentives), self.c.email_privacy]))
        found.discard(None)
        self.assertEqual(found, {API, BOFIP, CNIL})
        self.assertFalse(found & rows("esclusa"))
        self.assertEqual(sorted(found - rows("verificata")), [])
        path = os.path.join(REPO, "seed-eu-core", "eu_core", "countries", "fr.py")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn(chr(0x2014), text)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", text))


if __name__ == "__main__":
    unittest.main()
