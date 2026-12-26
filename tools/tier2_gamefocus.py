"""Re-ask tier-2 sealed info answers under the game-business-only prompt.

One worker owns one company-quarter; only jobs whose current sealed answer
fails the strict job_state gate are re-asked. Pinned evidence and its hash
are unchanged. Each attempt writes a new sealed answer from the same plan.
"""
import sys, json, pathlib, threading, traceback, collections, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
import hy4_rollout as R
import hy4_verify as V
import content_gate as G
from pipeline_config import Config

CFG = Config(); ROOT = P.ROOT; QDIR = P.QDIR
OUT = ROOT / "work/hy4_batch" / "rollout_all"
TIER2 = ["century", "gbits", "perfect", "bilibili", "bandai", "square", "segasammy",
         "ncsoft", "netmarble", "sea", "cdprojekt", "shiftup", "kakaogames", "dena"]
LOCK = threading.Lock()


def pairs():
    # 2023Q1 is a folded YoY base (no 本季要点 in the workbook), but its sealed
    # info answer still has to pass the same verifier for full-window coverage.
    return [(s, q) for q in CFG.QS for s in TIER2
            if P.load_plan(s, q, "facts") and P.load_plan(s, q, "info")]


def clean(s, q):
    d = QDIR / s / q; stem = f"{s}_{q}_info"
    if R.job_state(s, q, "info") != "ok": return False
    v = d / "verification.json"
    if not (v.exists() and P.read(v).get("pass")): return False
    part = ROOT / "work/extract" / s / "parts" / f"info_{q}.json"
    # 2023Q1 is the folded YoY base: no 本季要点 is shipped, so a sealed
    # base-year answer has no parts file to be newer than the answer.
    if q in CFG.QMAIN and not (part.exists() and part.stat().st_mtime >= (d / (stem + ".json")).stat().st_mtime):
        return False
    return True


def one(s, q, max_attempts):
    for k in range(max_attempts):
        try:
            st = R.one(s, q, "info", retries=0)
        except Exception as e:
            st = {"state": "error", "reason": f"{type(e).__name__}: {e}"}
        if st.get("state") == "ok":
            R.verify_one(s, q)
            R.parts_one(s, q)
            if clean(s, q):
                return {"slug": s, "quarter": q, "state": "ok", "attempt": k}
        else:
            st = {"state": st.get("state"), "reason": st.get("reason", "")[:120]}
    return {"slug": s, "quarter": q, "state": "failed", "attempt": max_attempts,
            "reason": str(st)[:200]}


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    attempts = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    only = sys.argv[3:] or None
    ps = [x for x in pairs() if not clean(*x) and (not only or x[0] in only or x[1] in only)]
    print("pending", len(ps), "workers", workers, "attempts", attempts, flush=True)
    done = []; bad = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, s, q, attempts): (s, q) for s, q in ps}
        for i, f in enumerate(as_completed(futs), 1):
            try: r = f.result()
            except Exception as e:
                s, q = futs[f]; r = {"slug": s, "quarter": q, "state": "error", "reason": traceback.format_exc(limit=2)[-200:]}
            done.append(r)
            if r["state"] != "ok": bad.append(r)
            print(f"[{i}/{len(ps)}]", r["slug"], r["quarter"], r["state"], r.get("attempt"), r.get("reason", ""), flush=True)
            if i % 10 == 0 or i == len(ps):
                P.save(OUT / "tier2_gamefocus_status.json",
                       {"pending": len(ps), "done": i, "states": dict(collections.Counter(x["state"] for x in done)),
                        "bad": bad, "results": done})
    return 0


if __name__ == "__main__":
    sys.exit(main())
