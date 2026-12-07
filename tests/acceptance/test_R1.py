"""Acceptance test for task R1: the eleven skills are renamed seed-eu-* so they install
next to the originals. Written by the orchestrator before the change (plan v3, section 3)."""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from _load import ROOT, load  # noqa: E402

OLD = ["scout", "investors", "plan", "deck", "closer", "market",
       "model", "coach", "terms", "dataroom", "updates"]
NEW = ["seed-eu-" + s for s in OLD]
OLD_REF = re.compile(r"\bseed-(%s)\b" % "|".join(OLD))


def text_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "acceptance")]
        for f in files:
            if f.endswith((".md", ".py", ".json", ".csv", ".txt", ".xml", ".eml", ".ics", ".html")):
                yield os.path.join(base, f)


class R1(unittest.TestCase):
    def test_eleven_seed_eu_folders_with_matching_name(self):
        for d in NEW:
            p = os.path.join(ROOT, d, "SKILL.md")
            self.assertTrue(os.path.isfile(p), d)
            with open(p, encoding="utf-8") as fh:
                self.assertRegex(fh.read(), r"(?m)^name: %s$" % re.escape(d))

    def test_no_old_skill_folder_left(self):
        left = [d for d in os.listdir(ROOT)
                if re.match(r"^seed-(?!eu-)", d) and os.path.isdir(os.path.join(ROOT, d))]
        self.assertEqual(left, [])

    def test_no_old_reference_in_text_files(self):
        hits = []
        for p in text_files():
            with open(p, encoding="utf-8", errors="replace") as fh:
                for n, line in enumerate(fh, 1):
                    if OLD_REF.search(line) and "Jakeschincariol" not in line:
                        hits.append("%s:%d" % (os.path.relpath(p, ROOT), n))
        self.assertEqual(hits[:10], [])

    def test_load_reads_seed_eu_model(self):
        mod = load("seed-eu-model", "model")
        self.assertTrue(hasattr(mod, "__file__"))
        self.assertIn("seed-eu-model", mod.__file__)

    def test_plugin_is_named_seed_skill_eu(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            plugin = json.load(fh)
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as fh:
            market = json.load(fh)
        self.assertEqual(plugin["name"], "seed-skill-eu")
        self.assertEqual(market["name"], "seed-skill-eu")
        self.assertEqual([p["name"] for p in market["plugins"]], ["seed-skill-eu"])

    def test_original_author_kept(self):
        with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8") as fh:
            self.assertIn("Schincariol", fh.read())
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
