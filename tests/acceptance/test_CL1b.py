"""Acceptance test for task CL1b: the closer keeps a legal-basis register in .closer-data/.

Every intro that draft writes adds one entry to <dir>/.closer-data/legal-basis.json, a JSON object
{"entries": [...]} keyed by investor id (a second draft of the same id replaces its entry, never
duplicates it). Each entry has: id, email, date (the --today of the draft), address_source (the
row's email_source), country (or None), basis, and rules.
basis is "prior_consent" when the row has prior_consent (then consent_date holds that date), else
"legitimate_interest". rules lists, for each rule id in the country pack's email_privacy.rules (the
same two EU ids when the row has no country), the dict {id, act, article, source} copied from
eu_core.rules.RULES: nothing is written by hand. A dry run and a refused row write nothing.
The command `legal-basis` prints the register; --json prints the entries, --id filters one.
All people and companies are fictional, on reserved .example domains."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from _load import load, FIX  # noqa: E402
from eu_core.rules import RULES  # noqa: E402

closer = load("seed-eu-closer", "closer")
F = os.path.join(FIX, "seed-eu-closer")
TODAY = "2026-10-26"
EU_IDS = ["gdpr_legitimate_interest", "eprivacy_unsolicited_email"]


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = closer.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def rule_dict(rid):
    r = [x for x in RULES if x.id == rid][0]
    return {"id": r.id, "act": r.act, "article": r.article, "source": r.source}


class CL1b(unittest.TestCase):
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

    def row(self, rid):
        return [r for r in self.rows if r["id"] == rid][0]

    def write(self):
        with open(os.path.join(self.d, "investors.json"), "w", encoding="utf-8") as fh:
            json.dump({"investors": self.rows}, fh)

    def draft(self, *extra):
        return run(["draft", "--dir", self.d, "--today", TODAY] + list(extra))

    def register(self):
        with open(os.path.join(self.d, ".closer-data", "legal-basis.json"), encoding="utf-8") as fh:
            return {e["id"]: e for e in json.load(fh)["entries"]}

    def test_one_entry_per_intro_with_source_and_rules(self):
        self.write()
        code, out, err = self.draft()
        self.assertEqual(code, 0, out + err)
        reg = self.register()
        self.assertEqual(len(reg), 6)
        e = reg["maya-chen"]
        self.assertEqual(e["email"], "maya@northlight.example")
        self.assertEqual(e["date"], TODAY)
        self.assertEqual(e["address_source"], self.row("maya-chen")["email_source"])
        self.assertIsNone(e["country"])
        self.assertEqual(e["basis"], "legitimate_interest")
        self.assertEqual(e["rules"], [rule_dict(i) for i in EU_IDS])

    def test_prior_consent_basis_and_country_rules(self):
        self.row("maya-chen").update({"country": "de", "prior_consent": "2026-10-01"})
        self.row("daniel-okafor")["country"] = "fr"
        self.write()
        self.draft()
        reg = self.register()
        self.assertEqual((reg["maya-chen"]["basis"], reg["maya-chen"]["consent_date"]),
                         ("prior_consent", "2026-10-01"))
        self.assertEqual(reg["maya-chen"]["country"], "de")
        self.assertEqual(reg["daniel-okafor"]["basis"], "legitimate_interest")
        self.assertEqual(reg["daniel-okafor"]["country"], "fr")
        for e in reg.values():
            for r in e["rules"]:
                self.assertTrue(r["source"].startswith("https://eur-lex.europa.eu/"), r)

    def test_dry_run_and_refused_rows_write_nothing(self):
        self.write()
        self.draft("--dry-run")
        self.assertFalse(os.path.exists(os.path.join(self.d, ".closer-data", "legal-basis.json")))
        del self.row("maya-chen")["email_source"]
        self.write()
        self.draft()
        self.assertNotIn("maya-chen", self.register())
        self.assertEqual(len(self.register()), 5)

    def test_redraft_replaces_and_command_prints(self):
        self.write()
        self.draft()
        self.draft("--ids", "maya-chen")
        self.assertEqual(len(self.register()), 6)
        code, out, err = run(["legal-basis", "--dir", self.d, "--json"])
        self.assertEqual(code, 0, out + err)
        rows = json.loads(out)
        self.assertEqual(sorted(r["id"] for r in rows), sorted(self.register()))
        code, out, err = run(["legal-basis", "--dir", self.d, "--json", "--id", "maya-chen"])
        self.assertEqual(code, 0, out + err)
        self.assertEqual([r["id"] for r in json.loads(out)], ["maya-chen"])
        code, out, err = run(["legal-basis", "--dir", self.d])
        self.assertEqual(code, 0, out + err)
        self.assertIn("maya-chen", out)
        self.assertIn("legitimate_interest", out)


if __name__ == "__main__":
    unittest.main()
