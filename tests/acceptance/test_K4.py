"""Acceptance test for task K4: seed-eu-scout takes the App Store country from the country pack.

Without --country, scout reads seed/config.json "startup.country" and uses that store. The UK
pack code is "uk" but the App Store uses ISO 3166-1 alpha-2, where the United Kingdom is "gb".
An explicit --country still wins. No config and no flag: "us", as before (tests/test_scout.py)."""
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

scout = load("seed-eu-scout", "scout")
DIR = os.path.join(REPO, "tests", "fixtures", "seed-eu-scout")


def seed_with(cc):
    d = tempfile.mkdtemp()
    st = {"name": "Lumeo Labs"}
    if cc:
        st["country"] = cc
    with open(os.path.join(d, "config.json"), "w", encoding="utf-8") as fh:
        json.dump({"startup": st}, fh)
    return d


def cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = scout.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class K4(unittest.TestCase):
    def test_store_code(self):
        self.assertEqual(scout.store_country("uk"), "gb")
        for cc in ("it", "de", "fr"):
            self.assertEqual(scout.store_country(cc), cc)

    def test_default_from_the_pack(self):
        self.assertEqual(scout.resolve_country(None, seed_with("it")), "it")
        self.assertEqual(scout.resolve_country(None, seed_with("uk")), "gb")
        self.assertEqual(scout.resolve_country(None, seed_with(None)), "us")
        self.assertEqual(scout.resolve_country(None, tempfile.mkdtemp()), "us")
        self.assertEqual(scout.resolve_country("fr", seed_with("it")), "fr")
        with self.assertRaises(scout.ScoutError):
            scout.resolve_country(None, seed_with("xx"))

    def test_cli_uses_the_pack(self):
        code, text, _ = cli("find", "dog walking", "--offline", DIR, "--dir", seed_with("uk"))
        self.assertEqual(code, 0)
        self.assertIn("(GB)", text)
        code, text, _ = cli("find", "dog walking", "--offline", DIR, "--dir", seed_with(None))
        self.assertIn("(US)", text)
        code, _, err = cli("find", "dog walking", "--offline", DIR, "--dir", seed_with("xx"))
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
