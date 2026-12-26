"""Batch driver for the remaining roster companies: local text -> HY4 -> Excel.

This is the promotion step that the two-company blind trial validated. It is
deliberately explicit about what it will NOT do:
  * no invented metrics: a company needs a real work/extract/<slug>/parts/metrics.json
  * no whole documents: only pinned evidence plans from tools/hy4_plan.py
  * no benchmark claims: for new companies the deterministic gates check the
    sealed answer itself; semantic review of key points stays a required step
  * no overwriting of the delivered workbook

usage: python -I tools/hy4_batch.py <command> [args]
  survey <quarter>                    dry-run coverage for every company
  textify <quarter> [<slug> ...]      textify local official raw docs for that quarter
  plans <quarter> [<slug> ...]        write pinned evidence plans
  extract <quarter> [<slug> ...]      run HY4 facts+info for planned companies
  verify <quarter> [<slug> ...]       deterministic gate for each sealed answer
  parts <quarter> [<slug> ...]        convert answers into work/extract parts
  report <quarter>                    consolidate every stage's status
"""
import sys, json, pathlib, subprocess, traceback, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
import hy4_plan as PL
import hy4_verify as V
import hy4_to_parts as T
from pipeline_config import Config

CFG = Config(); ROOT = P.ROOT; QDIR = P.QDIR
DELIVERED = {"tencent", "netease", "sony", "nintendo", "microsoft", "ea", "taketwo", "roblox", "krafton", "ubisoft", "37"}


def roster(args):
    return args or sorted(CFG.companies)


def statedir(quarter):
    d = ROOT / "work/hy4_batch" / f"rollout_{quarter}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(cmd):
    return subprocess.run([sys.executable, "-I", "-X", "utf8"] + cmd, cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def textify(quarter, slugs):
    """Textify only local raw docs whose text cache is missing."""
    out = {"quarter": quarter, "done": [], "failed": [], "skipped": []}
    for s in slugs:
        rd = P.RAW / CFG.companies[s]["raw_dir"]
        od = ROOT / "work/text" / s
        od.mkdir(parents=True, exist_ok=True)
        todo = sorted({f for f in P.rawdocs(s, quarter, "earnings") + P.rawdocs(s, quarter, "presentation") + P.rawdocs(s, quarter, "transcript")
                       if not (od / (f.stem + ".txt")).exists()})
        if not todo:
            out["skipped"].append(s); continue
        r = run([str(ROOT / "tools/textify.py"), str(rd), str(od), "^" + quarter])
        if r.returncode:
            out["failed"].append({"slug": s, "reason": (r.stderr or r.stdout)[-400:]}); continue
        missing = [f.stem + ".txt" for f in todo if not (od / (f.stem + ".txt")).exists()]
        (out["failed"] if missing else out["done"]).append({"slug": s, "files": len(todo), "missing": missing} if missing else s)
    return out


def plans(quarter, slugs):
    """Write pinned plans, but never replace a sealed trial/batch answer's plan."""
    out = {"quarter": quarter, "planned": [], "blocked": [], "failed": []}
    for s in slugs:
        try:
            d = QDIR / s / quarter
            if (d / f"{s}_{quarter}_facts.json").exists():
                out["blocked"].append({"slug": s, "reason": "sealed answer exists: plan is immutable"}); continue
            plan, rep = PL.make_plan(s, quarter)
            p = ROOT / "registry/evidence_plans" / f"{s}.yaml"
            import yaml
            old = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {"quarters": {}}
            old.setdefault("quarters", {})[quarter] = plan["quarters"][quarter]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(yaml.safe_dump(old, allow_unicode=True, sort_keys=False), encoding="utf-8")
            P.save(QDIR / s / quarter / "plan_report.json", rep)
            for t in ("facts", "info"):
                inp, _ = P.compose(s, quarter, t, P.load_plan(s, quarter, t))
                assert inp and len(inp) < P.MAX_INPUT_CHARS
            out["planned"].append({"slug": s, "facts": rep["facts"]["input_chars"], "info": rep["info"]["input_chars"]})
        except Exception as e:
            out["blocked"].append({"slug": s, "reason": f"{type(e).__name__}: {e}"})
    return out


def eligible(quarter, slugs):
    for s in slugs:
        mp = ROOT / "work/extract" / s / "parts/metrics.json"
        yield s, bool(mp.exists() and P.load_plan(s, quarter, "facts") and P.load_plan(s, quarter, "info"))


def metrics(quarter, slugs):
    """Derive company metric contracts, then refresh the facts plan hash
    (metrics_payload is part of the pinned facts input)."""
    import hy4_metrics as M
    out = {"quarter": quarter, "done": [], "failed": [], "skipped": []}
    for s in slugs:
        mp = ROOT / "work/extract" / s / "parts/metrics.json"
        if mp.exists():
            out["skipped"].append({"slug": s, "reason": "metric contract exists"}); continue
        if not P.load_plan(s, quarter, "facts"):
            out["skipped"].append({"slug": s, "reason": "no pinned facts plan"}); continue
        try:
            M.main(s, quarter, apply=True)
            g = P.read(QDIR / s / quarter / "metrics_gate.json")
            if not g["pass"]:
                out["failed"].append({"slug": s, "errors": g["errors"][:8]}); continue
            # metrics_payload changes compose(); regenerate both pinned plans.
            plan, rep = PL.make_plan(s, quarter)
            import yaml
            p = ROOT / "registry/evidence_plans" / f"{s}.yaml"
            old = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {"quarters": {}}
            old.setdefault("quarters", {})[quarter] = plan["quarters"][quarter]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(yaml.safe_dump(old, allow_unicode=True, sort_keys=False), encoding="utf-8")
            P.save(QDIR / s / quarter / "plan_report.json", rep)
            out["done"].append({"slug": s, "metrics": g["metrics"], "usage": g["usage"]})
        except Exception as e:
            out["failed"].append({"slug": s, "reason": f"{type(e).__name__}: {e}"})
    return out


def refresh_facts_pin(s, quarter):
    """metrics_payload is part of the pinned facts input; re-pin after a contract
    is applied so the sealed request is reproducible from the plan alone."""
    import yaml
    import hy4_metrics as M
    inp, _ = M.compose(s, quarter)
    p = ROOT / "registry/evidence_plans" / f"{s}.yaml"
    d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    d.setdefault("quarters", {}).setdefault(quarter, {})["facts"]["input_sha256"] = (
        hashlib.sha256(inp.encode()).hexdigest())
    p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
    P.save(QDIR / s / quarter / "facts_repin.json",
           {"slug": s, "quarter": quarter, "input_sha256": hashlib.sha256(inp.encode()).hexdigest(),
            "reason": "metric contract applied after plan generation"})


def extract(quarter, slugs):
    out = {"quarter": quarter, "done": [], "failed": [], "skipped": [], "repaired": []}
    for s, ok in eligible(quarter, slugs):
        if s in DELIVERED:
            out["skipped"].append({"slug": s, "reason": "delivered workbook: no re-extraction"}); continue
        d = QDIR / s / quarter; stem = f"{s}_{quarter}_"
        if ok:
            pl = P.load_plan(s, quarter, "facts")
            inp, _ = P.compose(s, quarter, "facts", pl)
            if hashlib.sha256(inp.encode()).hexdigest() != pl.get("input_sha256"):
                refresh_facts_pin(s, quarter)
        if not ok:
            out["skipped"].append({"slug": s, "reason": "no metrics contract or no pinned plan"}); continue
        if (d / (stem + "facts.json")).exists() and (d / (stem + "info.json")).exists():
            # A sealed answer with a deterministic quote/length failure is not
            # deliverable: re-ask that task from the same pinned evidence.
            todo = [t for t in ("facts", "info")
                    if not P.read(d / (stem + t + "_gates.json"))["pass"]]
            if not todo:
                out["skipped"].append({"slug": s, "reason": "already sealed"}); continue
            try:
                for t in todo: P.cmd_extract(s, quarter, t)
                bad = [(t, P.read(d / (stem + t + "_gates.json"))["quote_failures"]) for t in todo]
                out["repaired"].append({"slug": s, "tasks": todo, "remaining": bad})
            except Exception as e:
                out["failed"].append({"slug": s, "reason": f"{type(e).__name__}: {e}"})
            continue
        try:
            r = P.cmd_extract(s, quarter)
            out["done"].append({"slug": s, "usage": r})
        except Exception as e:
            out["failed"].append({"slug": s, "reason": f"{type(e).__name__}: {e}"})
    return out


def verify(quarter, slugs):
    out = {"quarter": quarter, "passed": [], "failed": [], "skipped": []}
    for s in slugs:
        if s in DELIVERED:
            out["skipped"].append({"slug": s, "reason": "delivered workbook: no re-verification"}); continue
        d = QDIR / s / quarter; stem = f"{s}_{quarter}_"
        if not (d / (stem + "facts.json")).exists() or not (d / (stem + "info.json")).exists():
            out["skipped"].append({"slug": s, "reason": "no sealed answers"}); continue
        try:
            # no benchmark for new companies: their numbers are not in the delivered workbook
            V.main(s, quarter)
            r = P.read(d / "verification.json")
            (out["passed"] if r["pass"] else out["failed"]).append(
                {"slug": s, "errors": r["errors"]} if r["errors"] else s)
        except Exception as e:
            out["failed"].append({"slug": s, "reason": f"{type(e).__name__}: {e}"})
    return out


def parts(quarter, slugs):
    out = {"quarter": quarter, "done": [], "failed": [], "skipped": []}
    for s in slugs:
        if s in DELIVERED:
            out["skipped"].append({"slug": s, "reason": "delivered parts: no overwrite"}); continue
        d = QDIR / s / quarter; stem = f"{s}_{quarter}_"
        if not (d / "verification.json").exists() or not P.read(d / "verification.json")["pass"]:
            out["skipped"].append({"slug": s, "reason": "gate not passed"}); continue
        try:
            r = T.emit(s, quarter, apply=True)
            (out["done"] if not r["problems"] and r.get("applied") else out["failed"]).append(
                {"slug": s, **r} if r["problems"] else s)
        except Exception as e:
            out["failed"].append({"slug": s, "reason": traceback.format_exc(limit=2)[-600:]})
    return out


def report(quarter):
    rows = []
    for s in sorted(CFG.companies):
        d = QDIR / s / quarter
        mp = ROOT / "work/extract" / s / "parts/metrics.json"
        v = P.read(d / "verification.json") if (d / "verification.json").exists() else None
        c = P.read(d / "conversion_report.json") if (d / "conversion_report.json").exists() else None
        rows.append({"slug": s, "tier": CFG.companies[s]["tier"], "delivered": s in DELIVERED,
                     "metrics": mp.exists(), "text": (ROOT / "work/text" / s).exists(),
                     "plan": bool(P.load_plan(s, quarter, "facts")),
                     "sealed": bool((d / f"{s}_{quarter}_facts.json").exists()),
                     "gate_pass": bool(v and v["pass"]),
                     "gate_errors": len(v["errors"]) if v else None,
                     "parts": bool(c and c.get("applied")),
                     "facts": c["facts"] if c else 0, "info": c["info"] if c else 0})
    return {"quarter": quarter, "companies": rows,
            "summary": {k: sum(bool(r[k]) for r in rows) for k in
                        ("metrics", "text", "plan", "sealed", "gate_pass", "parts")}}


def main():
    cmd, quarter = sys.argv[1], sys.argv[2]
    slugs = roster(sys.argv[3:])
    d = statedir(quarter)
    fn = {"survey": lambda: PL.main("all", "all", quarter),
          "textify": lambda: textify(quarter, slugs),
          "plans": lambda: plans(quarter, slugs),
          "metrics": lambda: metrics(quarter, slugs),
          "extract": lambda: extract(quarter, slugs),
          "verify": lambda: verify(quarter, slugs),
          "parts": lambda: parts(quarter, slugs),
          "report": lambda: report(quarter)}[cmd]
    r = fn()
    if isinstance(r, dict):
        P.save(d / f"{cmd}.json", r)
        print(json.dumps(r, ensure_ascii=False, indent=2)[:6000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
