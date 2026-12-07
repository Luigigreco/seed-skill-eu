"""Acceptance test for task K3b: seed-eu-coach and seed-eu-updates use the country pack.

The country comes from seed/config.json "startup.country". Money is in the pack's currency
(uk keeps 1.5M style with the pound sign; it, de and fr write the amount in full, like
seed-eu-plan). A call time given in UTC is shown in the pack's time zone with the EU summer
time rule (legal source not yet in docs/norms.md): from 01:00 UTC on the last Sunday of March to 01:00 UTC on
the last Sunday of October. Without a country both skills are unchanged (their own tests)."""
import datetime
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tests"))
from _load import load  # noqa: E402

coach = load("seed-eu-coach", "coach")
upd = load("seed-eu-updates", "update")
FIX = os.path.join(REPO, "tests", "fixtures", "seed-eu-updates")
NBSP, NNBSP = " ", " "
UTC = datetime.datetime


def read_clean(path):
    with open(path, encoding="utf-8") as fh:
        return json.loads(fh.read().replace("$", ""))


class K3bCoach(unittest.TestCase):
    def test_money(self):
        self.assertEqual(coach.money(1500000), "$1.5M")
        self.assertEqual(coach.money(1500000, cc="uk"), "£1.5M")
        self.assertEqual(coach.money(3.75, cc="uk"), "£3.75")
        self.assertEqual(coach.money(1500000, cc="it"), "1.500.000" + NBSP + "€")
        self.assertEqual(coach.money(3.75, cc="de"), "3,75" + NBSP + "€")

    def test_eu_summer_time(self):
        f = coach.utc_to_local
        self.assertEqual(f(UTC(2026, 3, 29, 0, 59), "it"), UTC(2026, 3, 29, 1, 59))
        self.assertEqual(f(UTC(2026, 3, 29, 1, 0), "it"), UTC(2026, 3, 29, 3, 0))
        self.assertEqual(f(UTC(2026, 10, 25, 0, 59), "de"), UTC(2026, 10, 25, 2, 59))
        self.assertEqual(f(UTC(2026, 10, 25, 1, 0), "fr"), UTC(2026, 10, 25, 2, 0))
        self.assertEqual(f(UTC(2026, 7, 1, 12, 0), "uk"), UTC(2026, 7, 1, 13, 0))
        self.assertEqual(f(UTC(2026, 12, 1, 12, 0), "uk"), UTC(2026, 12, 1, 12, 0))
        self.assertEqual(f(UTC(2027, 3, 28, 1, 0), "it"), UTC(2027, 3, 28, 3, 0))

    def test_call_time_in_the_pack_zone(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.ics")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("BEGIN:VEVENT\nDTSTART:20261105T150000Z\nEND:VEVENT\n")
            when = coach.read_call(p, cc="it")["when"]
            self.assertIn("4:00 PM", when)
            self.assertIn("Europe/Rome", when)
            self.assertNotIn("ET", when)
            self.assertIn("ET", coach.read_call(p)["when"])


class K3bUpdates(unittest.TestCase):
    def test_money(self):
        self.assertEqual(upd.money(1500000), "$1,500,000")
        self.assertEqual(upd.short_money(1500000), "$1.5M")
        self.assertEqual(upd.money(1500000, cc="fr"), "1" + NNBSP + "500" + NNBSP + "000" + NBSP + "€")
        self.assertEqual(upd.short_money(1500000, cc="uk"), "£1.5M")
        self.assertEqual(upd.short_money(1500000, cc="it"), "1.500.000" + NBSP + "€")

    def test_update_in_pounds(self):
        metrics = read_clean(os.path.join(FIX, "metrics.json"))
        cfg = read_clean(os.path.join(FIX, "config.json"))
        cfg["startup"]["country"] = "uk"
        text, _ = upd.investor_update(metrics, "2026-11", cfg)
        self.assertIn("£", text)
        self.assertNotIn("$", text)


if __name__ == "__main__":
    unittest.main()
