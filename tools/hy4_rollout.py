"""Run the pinned HY4 extraction across the full delivery window in parallel.

One worker owns one company-quarter; no two workers write the same directory.
Evidence plans are read-only here. A task whose deterministic quote gate fails
is re-asked from the same pinned evidence, up to two retries, never loosened.

usage: python -I tools/hy4_rollout.py extract <quarters...> [--workers N]
"""
import sys, json, pathlib, hashlib, threading, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
from pipeline_config import Config

CFG = Config(); ROOT = P.ROOT; QDIR = P.QDIR
DELIVERED = {"tencent", "netease", "sony", "nintendo", "microsoft", "ea", "taketwo", "roblox", "krafton", "ubisoft", "37"}
OUT = ROOT / "work/hy4_batch" / "rollout_all"
OUT.mkdir(parents=True, exist_ok=True)
LOCK = threading.Lock()


def status_path():
    return OUT / "extract_status.json"


def write_status(d):
    with LOCK:
        P.save(status_path(), d)


def job_state(slug, quarter, task):
    d = QDIR / slug / quarter; stem = f"{slug}_{quarter}_{task}"
    a, u, g, src = (d / (stem + ".json"), d / (stem + "_usage.json"),
                    d / (stem + "_gates.json"), d / (stem + "_sources.json"))
    if not (a.exists() and u.exists() and g.exists() and src.exists()): return "missing"
    if not P.read(g)["pass"]: return "gate_failed"
    # An empty answer that declares every metric missing is not a deliverable:
    # re-ask from the same pinned evidence with the generic-quarter prompt.
    import hy4_verify as V
    if P.read(u).get("model") == "hy4-ioa":
        stem_f = f"{slug}_{quarter}_{task}"
        errs = V.check_answer(task, P.read(a), P.read(src), slug)
        if errs: return "gate_failed"
    plan = P.load_plan(slug, quarter, task)
    if P.read(u).get("system_sha256") != plan.get("system_sha256"): return "prompt_drift"
    if P.read(u).get("input_sha256") != plan.get("input_sha256"): return "hash_drift"
    if (d / (stem + ".json")).stat().st_mtime > (d / (stem + "_gates.json")).stat().st_mtime:
        return "gate_stale"  # gate was computed by an older verification rule
    # The desktop gateway maps this deployment to Hy4 (hy4-ioa); the plain
    # CLI /v1/messages route served claude-opus-5.5. Answers sealed through
    # that old route are not HY4 deliverables and must be re-asked from the
    # same pinned evidence on the HY4 route.
    if P.read(u).get("model") != "hy4-ioa": return "wrong_route"
    return "ok"


def one(slug, quarter, task, retries=2):
    last = "missing"
    for attempt in range(retries + 1):
        try:
            P.cmd_extract(slug, quarter, task)
            last = job_state(slug, quarter, task)
            if last == "ok": return {"slug": slug, "quarter": quarter, "task": task, "state": "ok", "attempt": attempt}
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
    return {"slug": slug, "quarter": quarter, "task": task,
            "state": "error" if last.startswith(("HTTPError", "ReadTimeout", "ConnectionError")) else last,
            "reason": last, "attempt": retries}


def verify_one(slug, quarter):
    """Deterministic full-coverage gate; no benchmark exists for new companies."""
    import hy4_verify as V
    d = QDIR / slug / quarter; stem = f"{slug}_{quarter}_"
    if not ((d / (stem + "facts.json")).exists() and (d / (stem + "info.json")).exists()):
        return {"slug": slug, "quarter": quarter, "state": "no_sealed"}
    try:
        V.main(slug, quarter)
        r = P.read(d / "verification.json")
        return {"slug": slug, "quarter": quarter, "state": "ok" if r["pass"] else "gate_failed",
                "errors": r["errors"][:6]}
    except Exception as e:
        return {"slug": slug, "quarter": quarter, "state": "error", "reason": f"{type(e).__name__}: {e}"}


def parts_one(slug, quarter):
    import hy4_to_parts as T
    d = QDIR / slug / quarter
    v = d / "verification.json"
    if not (v.exists() and P.read(v)["pass"]):
        return {"slug": slug, "quarter": quarter, "state": "gate_not_passed"}
    try:
        r = T.emit(slug, quarter, apply=True)
        return {"slug": slug, "quarter": quarter,
                "state": "ok" if not r["problems"] and r.get("applied") else "failed",
                "problems": r["problems"][:6], "facts": r["facts"], "info": r["info"]}
    except Exception as e:
        return {"slug": slug, "quarter": quarter, "state": "error", "reason": f"{type(e).__name__}: {e}"}


def stage(stage_name, quarters, workers):
    rows = []
    for q in quarters:
        for s in sorted(CFG.companies):
            if s in DELIVERED: continue
            if not (ROOT / "work/extract" / s / "parts/metrics.json").exists(): continue
            if not (P.load_plan(s, q, "facts") and P.load_plan(s, q, "info")): continue
            rows.append((s, q))
    fn = {"verify": verify_one, "parts": parts_one}[stage_name]
    print(stage_name, "candidates", len(rows), "workers", workers, flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, s, q): (s, q) for s, q in rows}
        for i, f in enumerate(as_completed(futs), 1):
            try: r = f.result()
            except Exception as e:
                s, q = futs[f]; r = {"slug": s, "quarter": q, "state": "error", "reason": str(e)}
            results.append(r)
            if i % 20 == 0 or i == len(rows):
                print(f"[{i}/{len(rows)}]", {k: sum(x["state"] == k for x in results) for k in
                                            ("ok", "gate_failed", "failed", "gate_not_passed", "no_sealed", "error")}, flush=True)
    P.save(OUT / f"{stage_name}_status.json",
           {"results": results, "states": {k: sum(x["state"] == k for x in results) for k in
                                          set(x["state"] for x in results)}})
    return results


def main():
    cmd = sys.argv[1]
    args = [x for x in sys.argv[2:] if not x.startswith("--")]
    workers = 4
    for x in sys.argv[2:]:
        if x.startswith("--workers"): workers = int(x.split("=")[1])
    quarters = args or list(CFG.QMAIN)
    if cmd in ("verify", "parts"):
        return stage(cmd, quarters, workers)
    jobs = []
    for q in quarters:
        for s in sorted(CFG.companies):
            if s in DELIVERED: continue
            if not (ROOT / "work/extract" / s / "parts/metrics.json").exists(): continue
            fp, ip = P.load_plan(s, q, "facts"), P.load_plan(s, q, "info")
            if not (fp and ip): continue
            for t in ("facts", "info"):
                st = job_state(s, q, t)
                if st != "ok": jobs.append((s, q, t, st))
    print("pending tasks", len(jobs), "workers", workers, flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, s, q, t): (s, q, t, st) for s, q, t, st in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                r = f.result()
            except Exception as e:
                s, q, t, st = futs[f]
                r = {"slug": s, "quarter": q, "task": t, "state": "error", "reason": traceback.format_exc(limit=2)[-300:]}
            results.append(r)
            print(f"[{i}/{len(jobs)}]", r["slug"], r["quarter"], r["task"], r["state"],
                  r.get("reason", "")[:120], flush=True)
            if i % 10 == 0 or i == len(jobs):
                write_status({"pending": len(jobs), "done": i,
                              "states": {k: sum(x["state"] == k for x in results) for k in
                                         ("ok", "gate_failed", "hash_drift", "prompt_drift", "wrong_route",
                                          "gate_stale", "missing", "error")},
                              "results": results})
    return 0


if __name__ == "__main__":
    sys.exit(main())
