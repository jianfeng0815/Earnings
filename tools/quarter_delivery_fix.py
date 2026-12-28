"""按分片并行刷新「一家一季」单元的数字阶段并做全量验收。

用法：
  python -I tools/quarter_delivery_fix.py work/quarter_delivery/_runs/fix_00.json
         [--units N] [--inner N]
"""
import sys, json, pathlib, subprocess, collections, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Q.ROOT
LOG = Q.OUT / "_runs"
RUNS = LOG / "fix_runs"
RUNS.mkdir(parents=True, exist_ok=True)
PY = sys.executable
DRIVER = ROOT / "tools/quarter_delivery.py"


def run(t, inner):
    s, q = t
    cmd = [PY, "-I", "-X", "utf8", str(DRIVER), s, q, "--concurrency", str(inner),
           "--facts-refresh"]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    log = RUNS / f"{s}_{q}.log"
    log.write_text((r.stdout or "") + "\n=== STDERR ===\n" + (r.stderr or ""), encoding="utf-8")
    p = Q.d_of(s, q) / "delivery.json"
    out = {"slug": s, "quarter": q, "returncode": r.returncode,
           "elapsed_s": round(time.time() - t0, 1), "log": str(log.relative_to(ROOT))}
    if p.exists():
        d = Q.load(p)
        out.update({"pass": d["pass"], "errors": len(d["errors"]), "stats": d["stats"]})
    fs, conf = Q.all_facts(s, q) if p.exists() else ([], [])
    out["facts"] = len(fs); out["conflicts"] = len(conf)
    out["tail"] = (r.stdout or r.stderr or "")[-500:]
    return out


def arg(k, default=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else default


def main():
    plan = pathlib.Path(sys.argv[1])
    us = [tuple(x) for x in json.loads(plan.read_text(encoding="utf-8"))]
    workers, inner = int(arg("--units", 3)), int(arg("--inner", 3))
    tag = plan.stem
    results = []
    print("FIX", tag, "units", len(us), "workers", workers, "inner", inner, flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run, u, inner): u for u in us}
        for f in as_completed(futs):
            u = futs[f]
            try: r = f.result()
            except Exception as e: r = {"slug": u[0], "quarter": u[1], "error": str(e)}
            results.append(r)
            print("DONE", r.get("slug"), r.get("quarter"), "pass", r.get("pass"),
                  "errors", r.get("errors"), "facts", r.get("facts"),
                  "conf", r.get("conflicts"), "rc", r.get("returncode"),
                  "s", r.get("elapsed_s"), flush=True)
            Q.save(LOG / f"results_{tag}.json", sorted(results, key=lambda x: (x["slug"], x["quarter"])))
    print("FIX_SUMMARY", tag, dict(collections.Counter(
        "pass" if r.get("pass") else "fail" for r in results)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
