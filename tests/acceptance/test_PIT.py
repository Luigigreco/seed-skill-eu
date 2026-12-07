"""Acceptance test for task PIT: the Italian country pack eu_core/countries/it.py.

Every legal source must be a `verificata` row of docs/norms.md (task N1IT) or docs/sources.md
(task A1). Values of the art. 29 deduction come from N1IT: 30% (c. 7-bis), EUR 1 000 000
(c. 3-bis), 3 years (c. 3), 5 years from registration and the 25% stake limit (c. 7-bis,
second paragraph). The employer payroll overhead has no single verified rate in Italy: the
pack declares value None and points to INPS, so the user supplies the rate."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core import rules  # noqa: E402
from eu_core.countries import Country, available, load  # noqa: E402

N = "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legge:2012-10-18;179~"
ART26, ART29 = N + "art26", N + "art29"


def verified_urls():
    urls = set()
    for name in ("norms.md", "sources.md"):
        with open(os.path.join(REPO, "docs", name), encoding="utf-8") as fh:
            for line in fh:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 4 and cells[2] == "verificata":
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


class PIT(unittest.TestCase):
    def setUp(self):
        self.c = load("it")

    def test_identity(self):
        self.assertIsInstance(self.c, Country)
        self.assertEqual((self.c.code, self.c.currency, self.c.tz, self.c.language),
                         ("it", "EUR", "Europe/Rome", "it"))
        self.assertIn("it", available())

    def test_registry(self):
        self.assertEqual(self.c.registry, {"name": "Registro Imprese (InfoCamere)",
                                           "url": "https://www.registroimprese.it/",
                                           "free_search": True, "paid_documents": True})

    def test_instruments(self):
        ids = {i["id"] for i in self.c.instruments}
        self.assertEqual(ids, {"equity_increase_premium", "convertible_shareholder_loan",
                               "sfp", "quota_categories"})
        by = {i["id"]: i for i in self.c.instruments}
        self.assertEqual(by["sfp"]["source"], ART26)
        self.assertEqual(by["sfp"]["paragraphs"], [7])
        self.assertEqual(by["quota_categories"]["source"], ART26)
        self.assertEqual(by["quota_categories"]["paragraphs"], [2, 3])
        for i in ("equity_increase_premium", "convertible_shareholder_loan"):
            self.assertIsNone(by[i]["source"], i)
            self.assertTrue(by[i]["contractual"], i)

    def test_startup_deduction(self):
        (t,) = [t for t in self.c.tax_incentives if t["id"] == "startup_irpef_deduction"]
        self.assertEqual(t["source"], ART29)
        self.assertEqual({k: t[k] for k in ("rate_pct", "max_investment_eur", "holding_years",
                                            "max_years_from_registration", "max_stake_pct")},
                         {"rate_pct": 30, "max_investment_eur": 1000000, "holding_years": 3,
                          "max_years_from_registration": 5, "max_stake_pct": 25})

    def test_email_privacy_points_to_eu_rules(self):
        ids = self.c.email_privacy["rules"]
        self.assertEqual(ids, ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"])
        for i in ids:
            rules.get(i)
        self.assertIsNone(self.c.email_privacy["national_law"])

    def test_payroll_overhead_is_declared_unknown(self):
        p = self.c.payroll_overhead
        self.assertIsNone(p["value"])
        self.assertEqual(p["source"], "https://www.inps.it/")
        self.assertTrue(p.get("note"))

    def test_every_legal_source_is_verified(self):
        found = [s for s in sources([self.c.registry, list(self.c.instruments),
                                     list(self.c.tax_incentives), self.c.email_privacy])
                 if s is not None]
        self.assertTrue(found)
        missing = sorted(set(found) - verified_urls())
        self.assertEqual(missing, [])

    def test_no_em_dash_no_email(self):
        path = os.path.join(REPO, "seed-eu-core", "eu_core", "countries", "it.py")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn(chr(0x2014), text)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", text))


if __name__ == "__main__":
    unittest.main()
