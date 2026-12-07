"""Acceptance test for task CL1c: English drafts for a European founder, time zone from the pack,
a "not legal advice" note, and no CAN-SPAM.

1. book: without --tz the zone is the tz of the pack of startup.country (it -> Europe/Rome). Without
   --tz and without startup.country, book fails with a message that asks for --tz (exit not 0, no
   traceback). An explicit --tz still wins.
2. CAN-SPAM, a US law, appears nowhere: not in closer.py, SKILL.md or template.txt, and not in the
   draft output when founder.company_address is empty.
3. draft prints a line that says the legal basis notes are "not legal advice"; SKILL.md says it too.
4. Drafts stay in English, and the raise is written in the pack's currency: startup.country it gives
   the euro sign, uk gives the pound sign. With no country the old form stays ($).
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
from _load import load, FIX  # noqa: E402

closer = load("seed-eu-closer", "closer")
F = os.path.join(FIX, "seed-eu-closer")
SKILL = os.path.join(REPO, "seed-eu-closer")
TODAY = "2026-10-26"


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = closer.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CL1c(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        shutil.copy(os.path.join(F, "config.json"), self.d)
        shutil.copy(os.path.join(F, "investors.json"), self.d)

    def tearDown(self):
        shutil.rmtree(self.d)

    def config(self, **startup):
        p = os.path.join(self.d, "config.json")
        with open(p, encoding="utf-8") as fh:
            cfg = json.load(fh)
        cfg["startup"].update(startup)
        cfg["startup"] = {k: v for k, v in cfg["startup"].items() if v is not None}
        return p, cfg

    def set_startup(self, **startup):
        p, cfg = self.config(**startup)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)

    def set_founder(self, **founder):
        p = os.path.join(self.d, "config.json")
        with open(p, encoding="utf-8") as fh:
            cfg = json.load(fh)
        cfg["founder"].update(founder)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)

    def body(self, rid="maya-chen"):
        with open(os.path.join(self.d, "outreach", rid + "-1.eml"), "rb") as fh:
            import email
            import email.policy
            msg = email.message_from_bytes(fh.read(), policy=email.policy.default)
        return msg.get_content().replace("\r\n", "\n")

    def book(self, *extra):
        self.assertEqual(run(["draft", "--dir", self.d, "--today", TODAY])[0], 0)
        pp = os.path.join(self.d, "pipeline.json")
        with open(pp, encoding="utf-8") as fh:
            pipe = json.load(fh)
        for r in pipe["investors"]:
            if r["id"] == "maya-chen":
                r["status"] = "interested"   # book needs a reply; the reply flow is covered by test_closer
        with open(pp, "w", encoding="utf-8") as fh:
            json.dump(pipe, fh)
        return run(["book", "--dir", self.d, "--today", TODAY, "--id", "maya-chen",
                    "--start", "2026-11-05 10:00", "--link", "https://meet.example/abc"] + list(extra))

    def ics(self):
        with open(os.path.join(self.d, "calls", "maya-chen.ics"), encoding="utf-8") as fh:
            return fh.read()

    def test_book_time_zone_from_the_pack(self):
        self.set_startup(country="it")
        code, out, err = self.book()
        self.assertEqual(code, 0, out + err)
        self.assertIn("Europe/Rome", self.ics())
        code, out, err = run(["book", "--dir", self.d, "--today", TODAY, "--id", "maya-chen",
                              "--start", "2026-11-05 10:00", "--link", "https://meet.example/abc",
                              "--tz", "Europe/London"])
        self.assertEqual(code, 0, out + err)
        self.assertIn("Europe/London", self.ics())

    def test_book_without_tz_or_country_asks_for_tz(self):
        self.set_startup(country=None)
        code, out, err = self.book()
        self.assertNotEqual(code, 0)
        self.assertIn("--tz", out + err)
        self.assertNotIn("Traceback", err)

    def test_no_can_spam_anywhere(self):
        for name in ("closer.py", "SKILL.md", "template.txt"):
            with open(os.path.join(SKILL, name), encoding="utf-8") as fh:
                self.assertNotIn("CAN-SPAM", fh.read(), name)
        self.set_founder(company_address="")
        code, out, err = run(["draft", "--dir", self.d, "--today", TODAY])
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("CAN-SPAM", out + err)
        self.assertIn("not legal advice", out.lower())
        with open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("not legal advice", fh.read().lower())

    def test_english_drafts_in_the_pack_currency(self):
        self.set_startup(country="it")
        self.assertEqual(run(["draft", "--dir", self.d, "--today", TODAY])[0], 0)
        b = self.body()
        self.assertIn("Hi Maya,", b)
        self.assertIn(closer.OPTOUT, b)
        self.assertIn("We're raising a €1.5M seed.", b)
        self.assertNotIn("$", b)
        shutil.rmtree(os.path.join(self.d, "outreach"))
        os.remove(os.path.join(self.d, "pipeline.json"))
        self.set_startup(country="uk")
        self.assertEqual(run(["draft", "--dir", self.d, "--today", TODAY])[0], 0)
        self.assertIn("We're raising a £1.5M seed.", self.body())


if __name__ == "__main__":
    unittest.main()
