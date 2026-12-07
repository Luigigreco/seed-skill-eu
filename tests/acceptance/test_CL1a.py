"""Acceptance test for task CL1a: the closer gate on published addresses and the per-country cap.

1. An intro goes only to an address the fund or the investor publishes. Each row of investors.json
   carries email_source, an https URL of the page that shows the address. A row without it, or with
   a value that is not an https URL, is refused (the reason says "published") and the rest is drafted.
2. Each row may carry country (two letters). When that country's pack has
   email_privacy.national_law.prior_consent_required true (today de, UWG par. 7 Abs. 2 Nr. 2), a cold
   intro needs prior_consent, the date (YYYY-MM-DD) the addressee agreed; without it the row is refused
   and the reason names the national law. The rule is read from the pack, never hard-coded per country.
   The record in pipeline.json keeps country.
3. outreach.daily_cap_by_country (in seed/config.json) sets a cap per recipient country. Each value is
   a whole number from 1 to the existing MAX_CAP (50); each key is a country with a pack. No number is
   invented: without the key only daily_cap applies. batch holds the cold drafts of a country over its cap.
All people and companies here are fictional, on reserved .example domains."""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
from _load import load, FIX  # noqa: E402

closer = load("seed-eu-closer", "closer")
F = os.path.join(FIX, "seed-eu-closer")
TODAY = "2026-10-26"


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = closer.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CL1a(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        shutil.copy(os.path.join(F, "config.json"), self.d)
        with open(os.path.join(F, "investors.json"), encoding="utf-8") as fh:
            self.rows = json.load(fh)["investors"]
        for r in self.rows:
            r["email_source"] = r["sources"][0]
            r.pop("country", None)
            r.pop("prior_consent", None)

    def tearDown(self):
        shutil.rmtree(self.d)

    def write(self, cfg_outreach=None):
        with open(os.path.join(self.d, "investors.json"), "w", encoding="utf-8") as fh:
            json.dump({"investors": self.rows}, fh)
        if cfg_outreach is not None:
            p = os.path.join(self.d, "config.json")
            with open(p, encoding="utf-8") as fh:
                cfg = json.load(fh)
            cfg["outreach"].update(cfg_outreach)
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(cfg, fh)

    def row(self, rid):
        return [r for r in self.rows if r["id"] == rid][0]

    def draft(self):
        return run(["draft", "--dir", self.d, "--today", TODAY])

    def pipe(self):
        with open(os.path.join(self.d, "pipeline.json"), encoding="utf-8") as fh:
            return {r["id"]: r for r in json.load(fh)["investors"]}

    def test_unpublished_address_is_refused(self):
        del self.row("maya-chen")["email_source"]
        self.write()
        code, out, err = self.draft()
        self.assertRegex(out, r"REFUSED maya-chen: .*published")
        self.assertNotIn("maya-chen", self.pipe())
        self.assertEqual(len(self.pipe()), 5)

    def test_email_source_must_be_an_https_url(self):
        self.row("maya-chen")["email_source"] = "northlight.example/team/maya-chen"
        self.row("daniel-okafor")["email_source"] = "http://" + self.row("daniel-okafor")["sources"][0][8:]
        self.write()
        code, out, err = self.draft()
        for rid in ("maya-chen", "daniel-okafor"):
            self.assertRegex(out, r"REFUSED %s: .*published" % rid)
            self.assertNotIn(rid, self.pipe())

    def test_country_with_prior_consent_rule_needs_consent(self):
        self.row("maya-chen")["country"] = "de"
        self.row("daniel-okafor")["country"] = "fr"
        self.write()
        code, out, err = self.draft()
        m = re.search(r"REFUSED maya-chen: (.*)", out)
        self.assertIsNotNone(m, out)
        self.assertIn("UWG", m.group(1))
        self.assertIn("consent", m.group(1).lower())
        self.assertIn("daniel-okafor", self.pipe())
        self.assertEqual(self.pipe()["daniel-okafor"]["country"], "fr")
        self.row("maya-chen")["prior_consent"] = "2026-10-01"
        self.write()
        code, out, err = self.draft()
        self.assertNotRegex(out, r"REFUSED maya-chen")
        self.assertEqual(self.pipe()["maya-chen"]["country"], "de")

    def test_cap_by_country_rules(self):
        rules = closer.outreach_rules({"outreach": {"daily_cap_by_country": {"de": 2}}})
        self.assertEqual(rules["daily_cap_by_country"], {"de": 2})
        self.assertEqual(closer.outreach_rules({})["daily_cap_by_country"], {})
        for bad in ({"de": 51}, {"de": 0}, {"de": True}, {"germany": 2}, {"zz": 2}, ["de", 2]):
            with self.assertRaises(closer.CloserError, msg=str(bad)):
                closer.outreach_rules({"outreach": {"daily_cap_by_country": bad}})

    def test_batch_holds_drafts_over_the_country_cap(self):
        for rid in ("maya-chen", "daniel-okafor", "priya-raman"):
            self.row(rid)["country"] = "de"
            self.row(rid)["prior_consent"] = "2026-10-01"
        self.write({"daily_cap_by_country": {"de": 1}})
        code, out, err = self.draft()
        self.assertEqual(code, 0, out + err)
        code, out, err = run(["batch", "--json", "--dir", self.d, "--today", TODAY])
        self.assertEqual(code, 0, out + err)
        b = json.loads(out)
        ids = [r["id"] for r in b["recipients"]]
        self.assertEqual(sum(1 for i in ids if i in ("maya-chen", "daniel-okafor", "priya-raman")), 1)
        self.assertIn("maya-chen", ids)
        self.assertEqual(sorted(b["held"]), ["daniel-okafor", "priya-raman"])
        self.assertEqual(b["emails"], 4)


if __name__ == "__main__":
    unittest.main()
