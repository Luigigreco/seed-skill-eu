"""Acceptance test for task E2EA: the first five stages run end to end for each country pack.

For it, de, fr and uk a fresh seed folder for the fictional Lumeo Labs (fixtures/E2EA/lumeo.json)
goes through the real commands, each reading the files the stage before wrote:
plan init (startup.country set in config.json) -> scout compare (saved App Store responses) ->
market top-down, bottom-up, som -> model init, then run -> plan build ->
deck lint and build. One test per stage and country, 20 in all. Each stage must:
- exit 0 and write its file;
- carry the pack's currency (GBP for uk, EUR otherwise) where the file has one;
- show money only in that currency: no "$" and no "USD" in what it prints or writes for a reader
  (plan.md, deck.html), "£" for uk and "€" for the others;
- for scout, search the pack's App Store (GB for uk);
- for model, "model init" reads startup.country from config.json like the other stages: the
  assumptions.json it writes names that country, has no "currency" of its own (the pack sets it)
  and no "$" or "USD" anywhere, labels included, so a founder outside the US starts from an example
  in no foreign currency. The test only renames the company before "model run";
- for plan, raise no FIX item: the fixture is complete and its SOM covers the model's year 3;
- for deck, leave no lint issue and no amount the lint cannot trace to the seed files.
Every name, number and URL in the fixture is invented."""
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
from _load import load  # noqa: E402

scout = load("seed-eu-scout", "scout")
market = load("seed-eu-market", "market")
model = load("seed-eu-model", "model")
plan = load("seed-eu-plan", "plan")
deck = load("seed-eu-deck", "deck")
SCOUT_FIX = os.path.join(REPO, "tests", "fixtures", "seed-eu-scout")
with open(os.path.join(HERE, "fixtures", "E2EA", "lumeo.json"), encoding="utf-8") as fh:
    FX = json.load(fh)
TODAY = "2026-12-07"
CUR = {"it": "EUR", "de": "EUR", "fr": "EUR", "uk": "GBP"}
SYM = {"EUR": "€", "GBP": "£"}


def call(mod, argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = mod.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


def chain(cc):
    """Run every stage in a temp seed folder; return {stage: (code, out, err)} and the files."""
    tmp = tempfile.mkdtemp()
    seed = os.path.join(tmp, "seed")
    res, files = {}, {}
    try:
        res["plan_init"] = call(plan, ["init", "--dir", seed] + FX["plan_init"])
        cfg_path = os.path.join(seed, "config.json")
        with open(cfg_path, encoding="utf-8") as fh:
            cfg = json.load(fh)
        cfg["startup"]["country"] = cc
        with open(cfg_path, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
        res["find"] = call(scout, ["find", "dog walking", "--offline", SCOUT_FIX, "--dir", seed])
        res["scout"] = call(scout, ["compare"] + FX["scout_apps"] + [
            "--offline", SCOUT_FIX, "--dir", seed, "--today", TODAY, "--write"])
        m = []
        for name, args in (("top-down", FX["top_down"] + ["--country", cc]),
                           ("bottom-up", FX["bottom_up"] + ["--country", cc]),
                           ("som", FX["som"])):
            m.append(call(market, [name] + args + ["--dir", seed, "--today", TODAY, "--write"]))
        m.append(call(market, ["show", "--dir", seed]))
        res["market"] = (max(abs(c or 0) for c, _, _ in m), "".join(o for _, o, _ in m),
                         "".join(e for _, _, e in m))
        res["model_init"] = call(model, ["--dir", seed, "init"])
        ap = os.path.join(seed, "assumptions.json")
        with open(ap, encoding="utf-8") as fh:
            files["assumptions.json"] = fh.read()
        a = dict(json.loads(files["assumptions.json"]), **FX["assumptions_override"])
        with open(ap, "w", encoding="utf-8") as fh:
            json.dump(a, fh)
        res["model"] = call(model, ["--dir", seed, "run", "--write"])
        pj = os.path.join(seed, "plan.json")
        with open(pj, encoding="utf-8") as fh:
            p = json.load(fh)
        for s in p["sections"]:
            s.update(FX["sections"][s["key"]])
        with open(pj, "w", encoding="utf-8") as fh:
            json.dump(p, fh)
        res["plan"] = call(plan, ["--dir", seed, "build", "--today", TODAY])
        lint = call(deck, ["--dir", seed, "lint"])
        build = call(deck, ["--dir", seed, "build"])
        res["deck"] = (max(abs(lint[0] or 0), abs(build[0] or 0)), lint[1] + build[1], lint[2] + build[2])
        for name in ("competitors.json", "market.json", "model.json", "plan.json", "plan.md", "deck.html"):
            path = os.path.join(seed, name)
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    files[name] = fh.read()
        return res, files
    finally:
        shutil.rmtree(tmp)


class E2EA(unittest.TestCase):
    runs = {}

    @classmethod
    def run_for(cls, cc):
        if cc not in cls.runs:
            cls.runs[cc] = chain(cc)
        return cls.runs[cc]

    def stage_ok(self, cc, stage, wrote):
        res, files = self.run_for(cc)
        code, out, err = res[stage]
        self.assertEqual(code, 0, "%s %s: %s%s" % (cc, stage, out[-400:], err[-400:]))
        self.assertNotIn("Traceback", err)
        self.assertIn(wrote, files, "%s %s did not write %s" % (cc, stage, wrote))
        return out, files

    def no_dollar(self, cc, label, text):
        sym = SYM[CUR[cc]]
        self.assertNotIn("$", text, "%s %s shows $" % (cc, label))
        self.assertNotIn("USD", text, "%s %s shows USD" % (cc, label))
        self.assertIn(sym, text, "%s %s has no %s" % (cc, label, sym))

    def check_scout(self, cc):
        out, files = self.stage_ok(cc, "scout", "competitors.json")
        code, text, _ = self.run_for(cc)[0]["find"]
        self.assertEqual(code, 0)
        self.assertIn("(%s)" % scout.store_country(cc).upper(), text)

    def check_market(self, cc):
        out, files = self.stage_ok(cc, "market", "market.json")
        doc = json.loads(files["market.json"])
        self.assertEqual((doc.get("country"), doc.get("currency")), (cc, CUR[cc]))
        self.no_dollar(cc, "market output", out)

    def check_model(self, cc):
        code, out, err = self.run_for(cc)[0]["model_init"]
        self.assertEqual(code, 0, err)
        out, files = self.stage_ok(cc, "model", "model.json")
        a = json.loads(files["assumptions.json"])
        self.assertEqual(a.get("country"), cc)
        self.assertNotIn("currency", a)
        self.assertNotIn("$", files["assumptions.json"])
        self.assertNotIn("USD", files["assumptions.json"])
        doc = json.loads(files["model.json"])
        self.assertEqual((doc["summary"].get("country"), doc["summary"].get("currency")), (cc, CUR[cc]))
        self.no_dollar(cc, "model output", out)

    def check_plan(self, cc):
        out, files = self.stage_ok(cc, "plan", "plan.md")
        self.assertNotIn("FIX ", out, "%s plan build: %s" % (cc, out))
        self.no_dollar(cc, "plan.md", files["plan.md"])

    def check_deck(self, cc):
        out, files = self.stage_ok(cc, "deck", "deck.html")
        p = json.loads(files["plan.json"])
        seedfiles = {n: json.loads(files[n]) for n in ("model.json", "market.json", "competitors.json")}
        seedfiles["config.json"] = {"startup": p.get("startup", {}), "founder": p.get("founder", {})}
        issues = deck.lint(p, deck.build_slides(p), seedfiles)
        self.assertEqual([x for x in issues if "in none of" in x], [], cc)
        self.assertNotIn(" - ", "\n".join(l for l in out.splitlines() if l.startswith("  - ")), out)
        self.no_dollar(cc, "deck.html", files["deck.html"])


for _cc in ("it", "de", "fr", "uk"):
    for _st in ("scout", "market", "model", "plan", "deck"):
        def _t(self, cc=_cc, st=_st):
            getattr(self, "check_" + st)(cc)
        setattr(E2EA, "test_%s_%s" % (_cc, _st), _t)


if __name__ == "__main__":
    unittest.main()
