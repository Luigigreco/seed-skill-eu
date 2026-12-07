"""Acceptance test for task C3: eu_core.rules holds the EU rules that are `verificata`
in docs/norms.md (task N1EU), and nothing that is `esclusa`.

Values come from the verified rows: prospectus exemption as amended by Reg. (EU) 2024/2809
(EUR 12 000 000 over 12 months, national option EUR 5 000 000, applies from 2026-06-05);
crowdfunding Reg. (EU) 2020/1503 art. 1(2)(c) (EUR 5 000 000 over 12 months)."""
import dataclasses
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core.rules import RULES, Rule, get  # noqa: E402


def eu_rows(status):
    out = []
    with open(os.path.join(REPO, "docs", "norms.md"), encoding="utf-8") as fh:
        for line in fh:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4 and cells[0] == "eu" and cells[2] == status:
                out.append(cells[3])
    return out


class C3(unittest.TestCase):
    def test_rule_shape(self):
        self.assertEqual(tuple(f.name for f in dataclasses.fields(Rule)),
                         ("id", "act", "article", "kind", "summary", "values", "source"))
        self.assertTrue(all(isinstance(r, Rule) for r in RULES))
        self.assertEqual(len({r.id for r in RULES}), len(RULES))

    def test_every_rule_has_https_source(self):
        for r in RULES:
            self.assertTrue(r.source.startswith("https://"), r.id)

    def test_sources_are_exactly_the_verified_eu_rows(self):
        verified = eu_rows("verificata")
        self.assertEqual(len(verified), 4)
        self.assertEqual(sorted(r.source for r in RULES), sorted(verified))

    def test_no_excluded_rule(self):
        excluded = set(eu_rows("esclusa"))
        self.assertEqual(len(excluded), 1)
        self.assertFalse(excluded & {r.source for r in RULES})
        for r in RULES:
            for v in r.values.values():
                self.assertNotIn(v, (1000000, 8000000), r.id)

    def test_prospectus_exemption(self):
        r = get("prospectus_exemption")
        self.assertEqual(r.kind, "regulation")
        self.assertEqual(r.values, {"threshold_eur": 12000000, "national_option_eur": 5000000,
                                    "period_months": 12, "applies_from": "2026-06-05"})

    def test_crowdfunding(self):
        r = get("crowdfunding_ecsp")
        self.assertEqual(r.kind, "regulation")
        self.assertEqual(r.values, {"max_offer_eur": 5000000, "period_months": 12})

    def test_privacy_rules(self):
        self.assertEqual(get("gdpr_legitimate_interest").kind, "regulation")
        self.assertEqual(get("gdpr_legitimate_interest").values, {})
        e = get("eprivacy_unsolicited_email")
        self.assertEqual(e.kind, "directive")
        self.assertEqual(e.values, {})

    def test_unknown_rule(self):
        with self.assertRaises(KeyError):
            get("nope")

    def test_no_em_dash(self):
        path = os.path.join(REPO, "seed-eu-core", "eu_core", "rules.py")
        with open(path, encoding="utf-8") as fh:
            self.assertNotIn("\u2014", fh.read())


if __name__ == "__main__":
    unittest.main()
