"""Acceptance test for task PUK: the UK country pack eu_core/countries/uk.py.

Every legal source must be a `verificata` row of docs/norms.md (task N1UK) or docs/sources.md
(task A1). SEIS: 50%, GBP 200 000 per investor (ITA 2007 s. 257AB), GBP 250 000 per company and
trade younger than 3 years (Part 5A, s. 257DL and s. 257HF). EIS: 30%, GBP 1m per investor,
GBP 2m with knowledge-intensive shares (s. 158). ASA: longstop of at most 6 months (VCM33025).
Companies House: the free web search works without a key; the API needs a free key that the
user puts in COMPANIES_HOUSE_API_KEY. The key value never appears in what the pack returns."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core import rules  # noqa: E402
from eu_core.countries import Country, available, load  # noqa: E402
from eu_core.countries import uk  # noqa: E402

L = "https://www.legislation.gov.uk/"
WEB = "https://find-and-update.company-information.service.gov.uk/"
DEV = "https://developer.company-information.service.gov.uk/get-started"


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
            if k.endswith("source") and isinstance(v, str):
                yield v
            else:
                yield from sources(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from sources(v)


class PUK(unittest.TestCase):
    def setUp(self):
        self.c = load("uk")

    def test_identity_and_incentives(self):
        self.assertIsInstance(self.c, Country)
        self.assertEqual((self.c.code, self.c.currency, self.c.tz, self.c.language),
                         ("uk", "GBP", "Europe/London", "en"))
        self.assertIn("uk", available())
        by = {t["id"]: t for t in self.c.tax_incentives}
        self.assertEqual(set(by), {"seis", "eis"})
        s, e = by["seis"], by["eis"]
        self.assertEqual(s["source"], L + "ukpga/2007/3/section/257AB")
        self.assertEqual((s["rate_pct"], s["max_investment_gbp"], s["max_raise_gbp"],
                          s["max_trade_age_years"]), (50, 200000, 250000, 3))
        self.assertEqual(e["source"], L + "ukpga/2007/3/section/158")
        self.assertEqual((e["rate_pct"], e["max_investment_gbp"], e["max_investment_kic_gbp"]),
                         (30, 1000000, 2000000))

    def test_asa_and_email(self):
        (a,) = self.c.instruments
        self.assertEqual(a["id"], "asa")
        self.assertTrue(a["contractual"])
        self.assertEqual(a["longstop_max_months"], 6)
        em = self.c.email_privacy
        self.assertEqual(em["rules"], ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"])
        for i in em["rules"]:
            rules.get(i)
        self.assertEqual(em["national_law"]["source"], L + "uksi/2003/2426/regulation/22")
        self.assertTrue(em["national_law"]["individual_prior_consent"])
        self.assertIsNone(self.c.payroll_overhead["value"])
        self.assertTrue(self.c.payroll_overhead["source"].startswith("https://www.gov.uk/"))

    def test_without_key(self):
        for env in ({}, {"COMPANIES_HOUSE_API_KEY": ""}, {"COMPANIES_HOUSE_API_KEY": "  "}):
            r = uk.registry_access(env)
            self.assertEqual(r["mode"], "web", env)
            self.assertEqual(r["url"], WEB)
            self.assertIn(DEV, r["how_to_enable_api"])

    def test_with_fake_key(self):
        fake = "fake-key-0000"
        r = uk.registry_access({"COMPANIES_HOUSE_API_KEY": fake})
        self.assertEqual(r["mode"], "api")
        self.assertEqual(r["url"], "https://api.company-information.service.gov.uk/")
        self.assertEqual(r["key_env"], "COMPANIES_HOUSE_API_KEY")
        self.assertNotIn(fake, repr(r))
        self.assertNotIn(fake, repr(self.c))

    def test_sources_and_hygiene(self):
        found = set(sources([self.c.registry, list(self.c.instruments),
                             list(self.c.tax_incentives), self.c.email_privacy]))
        found.discard(None)
        self.assertGreaterEqual(len(found), 6)
        self.assertEqual(sorted(found - verified_urls()), [])
        path = os.path.join(REPO, "seed-eu-core", "eu_core", "countries", "uk.py")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn(chr(0x2014), text)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", text))
        self.assertNotIn("import requests", text)


if __name__ == "__main__":
    unittest.main()
