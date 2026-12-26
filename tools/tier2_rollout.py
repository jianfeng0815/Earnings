"""Tier-2 delivery driver: full 2023Q1-2026Q3 window, delivered-11 quality gates.

Only owns tier-2 company-quarter directories under work/hy4_batch. The
background all-roster rollout owns the same directories, so this driver never
writes a job that another process is currently writing: job_state() is the
single authority, and a fresh call only happens for tasks with no sealed
answer or a failed deterministic gate.

usage: python -I tools/tier2_rollout.py status
       python -I tools/tier2_rollout.py extract <quarters...> [--workers N] [--retries N]
       python -I tools/tier2_rollout.py verify <quarters...> [--workers N]
       python -I tools/tier2_rollout.py parts  <quarters...> [--workers N]
"""
import sys, json, pathlib, threading, traceback, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
import hy4_rollout as R
import hy4_verify as V
import hy4_to_parts as T
from pipeline_config import Config

CFG = Config(); ROOT = P.ROOT; QDIR = P.QDIR
OUT = ROOT / "work/hy4_batch/rollout_all"
LOCK = threading.Lock()
TIER2 = [s for s, c in CFG.companies.items() if c["tier"] == 2]
# 37 and ubisoft are already in the delivered 11-company workbook for 2024Q1-2026Q3.
DELIVERED_T2 = {"37", "ubisoft"}
# No company metric contract / no pinned official evidence. Never invent rows.
NOT_ELIGIBLE = {"kingsoft", "xindong"}


def eligible(slug, quarter):
    if slug not in TIER2: return False
    if quarter in CFG.QMAIN and slug in DELIVERED_T2: return False
    if slug in NOT_ELIGIBLE: return False
    if not (ROOT / "work/extract" / slug / "parts/metrics.json").exists(): return False
    return bool(P.load_plan(slug, quarter, "facts") and P.load_plan(slug, quarter, "info"))


def pairs(quarters):
    return [(s, q) for q in quarters for s in TIER2 if eligible(s, q)]


def status(quarters):
    ps = pairs(quarters)
    out = {"quarters": quarters, "company_quarters": len(ps), "facts": collections.Counter(),
           "info": collections.Counter(), "verify": collections.Counter(), "parts": collections.Counter(),
           "rows": []}
    for s, q in ps:
        d = QDIR / s / q; stem = f"{s}_{q}_"
        row = {"slug": s, "quarter": q}
        for t in ("facts", "info"):
            st = R.job_state(s, q, t)
            out[t][st] += 1; row[t] = st
        v = d / "verification.json"
        vs = "pass" if v.exists() and P.read(v)["pass"] else ("fail" if v.exists() else "none")
        out["verify"][vs] += 1; row["verify"] = vs
        part = (ROOT / "work/extract" / s / "parts" / f"facts_{q}.json").exists() and \
               (ROOT / "work/extract" / s / "parts" / f"info_{q}.json").exists()
        out["parts"]["yes" if part else "no"] += 1; row["parts"] = bool(part)
        out["rows"].append(row)
    for k in ("facts", "info", "verify", "parts"): out[k] = dict(out[k])
    P.save(OUT / "tier2_rollout_status.json", out)
    return out


def one(slug, quarter, task, retries):
    try:
        return R.one(slug, quarter, task, retries=retries)
    except Exception as e:
        return {"slug": slug, "quarter": quarter, "task": task, "state": "error",
                "reason": traceback.format_exc(limit=2)[-300:]}


def run_extract(quarters, workers, retries):
    jobs = [(s, q, t, R.job_state(s, q, t)) for s, q in pairs(quarters)
            for t in ("facts", "info") if R.job_state(s, q, t) != "ok"]
    print("pending tier2 tasks", len(jobs), "workers", workers, flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, s, q, t, retries): (s, q, t) for s, q, t, _ in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            r = f.result(); results.append(r)
            print(f"[{i}/{len(jobs)}]", r["slug"], r["quarter"], r["task"], r["state"],
                  r.get("reason", "")[:140], flush=True)
            if i % 10 == 0 or i == len(jobs):
                P.save(OUT / "tier2_extract_status.json",
                       {"pending": len(jobs), "done": i,
                        "states": dict(collections.Counter(x["state"] for x in results)),
                        "results": results})
    return results


def run_stage(name, quarters, workers):
    fn = {"verify": R.verify_one, "parts": R.parts_one}[name]
    ps = pairs(quarters)
    print(name, "candidates", len(ps), "workers", workers, flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, s, q): (s, q) for s, q in ps}
        for i, f in enumerate(as_completed(futs), 1):
            try: r = f.result()
            except Exception as e:
                s, q = futs[f]; r = {"slug": s, "quarter": q, "state": "error", "reason": str(e)}
            results.append(r)
            if i % 20 == 0 or i == len(ps):
                print(f"[{i}/{len(ps)}]", dict(collections.Counter(x["state"] for x in results)), flush=True)
    P.save(OUT / f"tier2_{name}_status.json",
           {"results": results, "states": dict(collections.Counter(x["state"] for x in results))})
    return results


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    args = [x for x in sys.argv[2:] if not x.startswith("--")]
    opts = [x for x in sys.argv[2:] if x.startswith("--")]
    workers = next((int(x.split("=")[1]) for x in opts if x.startswith("--workers=")), 4)
    retries = next((int(x.split("=")[1]) for x in opts if x.startswith("--retries=")), 2)
    quarters = args or list(CFG.QS)
    if cmd == "status":
        r = status(quarters)
        print(json.dumps({k: r[k] for k in ("quarters", "company_quarters", "facts", "info", "verify", "parts")},
                         ensure_ascii=False, indent=2))
    elif cmd == "extract": run_extract(quarters, workers, retries)
    elif cmd in ("verify", "parts"): run_stage(cmd, quarters, workers)
