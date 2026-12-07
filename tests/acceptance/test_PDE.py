"""Acceptance test for task PDE: the German country pack eu_core/countries/de.py.

Every legal source must be a `verificata` row of docs/norms.md (task N1DE) or docs/sources.md
(task A1). INVEST values come from the BAFA page and the Foerderrichtlinie of 6 March 2024:
15% acquisition grant, EUR 10 000 minimum investment, 3 years holding, EUR 100 000 grant per
person, EUR 50 000 grant per investment, 25% exit grant, applications until 2026-12-31 (Nr. 10).
Employer payroll overhead has no single verified rate: value None, the user supplies it."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core import rules  # noqa: E402
from eu_core.countries import Country, available, load  # noqa: E402

G = "https://www.gesetze-im-internet.de/"
BAFA = "https://www.bafa.de/DE/Wirtschaft/Beratung_Finanzierung/Invest/invest_node.html"
RL = ("https://www.bafa.de/SharedDocs/Downloads/DE/Wirtschaft/invest_richtlinie.pdf"
      "?__blob=publicationFile&v=4")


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
            if k in ("source", "deadline_source") and isinstance(v, str):
                yield v
            else:
                yield from sources(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from sources(v)


class PDE(unittest.TestCase):
    def setUp(self):
        self.c = load("de")

    def test_identity(self):
        self.assertIsInstance(self.c, Country)
        self.assertEqual((self.c.code, self.c.currency, self.c.tz, self.c.language),
                         ("de", "EUR", "Europe/Berlin", "de"))
        self.assertIn("de", available())

    def test_registry_and_instruments(self):
        self.assertEqual(self.c.registry["url"], "https://www.handelsregister.de/")
        self.assertTrue(self.c.registry["free_search"])
        by = {i["id"]: i for i in self.c.instruments}
        self.assertEqual(set(by), {"gmbh_capital_increase", "wandeldarlehen"})
        self.assertEqual(by["gmbh_capital_increase"]["source"], G + "gmbhg/__55.html")
        self.assertEqual(by["wandeldarlehen"]["source"], G + "bgb/__488.html")
        self.assertTrue(by["wandeldarlehen"]["contractual"])

    def test_invest_values_and_deadline(self):
        (t,) = [t for t in self.c.tax_incentives if t["id"] == "invest_grant"]
        self.assertEqual(t["source"], BAFA)
        self.assertEqual(t["deadline_source"], RL)
        self.assertEqual({k: t[k] for k in ("rate_pct", "min_investment_eur", "holding_years",
                                            "max_grant_per_person_eur",
                                            "max_grant_per_investment_eur", "exit_grant_pct",
                                            "applications_until")},
                         {"rate_pct": 15, "min_investment_eur": 10000, "holding_years": 3,
                          "max_grant_per_person_eur": 100000,
                          "max_grant_per_investment_eur": 50000, "exit_grant_pct": 25,
                          "applications_until": "2026-12-31"})

    def test_email_privacy(self):
        e = self.c.email_privacy
        self.assertEqual(e["rules"], ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"])
        for i in e["rules"]:
            rules.get(i)
        self.assertEqual(e["national_law"]["source"], G + "uwg_2004/__7.html")
        self.assertTrue(e["national_law"]["prior_consent_required"])

    def test_payroll_and_sources(self):
        p = self.c.payroll_overhead
        self.assertIsNone(p["value"])
        self.assertEqual(p["source"], "https://www.deutsche-rentenversicherung.de/")
        found = [s for s in sources([self.c.registry, list(self.c.instruments),
                                     list(self.c.tax_incentives), self.c.email_privacy])
                 if s is not None]
        self.assertGreaterEqual(len(found), 6)
        self.assertEqual(sorted(set(found) - verified_urls()), [])
        path = os.path.join(REPO, "seed-eu-core", "eu_core", "countries", "de.py")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn(chr(0x2014), text)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", text))


if __name__ == "__main__":
    unittest.main()
