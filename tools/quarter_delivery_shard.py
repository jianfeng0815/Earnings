"""按分片文件并行跑一组「一家一季」单元，每组独立日志与结果文件。

用法：
  python -I tools/quarter_delivery_shard.py work/quarter_delivery/_runs/shard_00.json
         [--units N] [--inner N] [--rounds N]
"""
import sys, json, pathlib, subprocess, collections, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Q.ROOT
OUT = Q.OUT
LOG = OUT / "_runs"
RUNS = LOG / "shard_runs"
RUNS.mkdir(parents=True, exist_ok=True)
PY = sys.executable
DRIVER = ROOT / "tools/quarter_delivery.py"


def run(t, inner, recheck, rnd, rounds):
    s, q = t
    cmd = [PY, "-I", "-X", "utf8", str(DRIVER), s, q, "--concurrency", str(inner)]
    if recheck: cmd += ["--recheck", "--rounds", str(rounds)]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    log = RUNS / (f"{s}_{q}.log" if rnd == 1 else f"{s}_{q}.round{rnd}.log")
    log.write_text((r.stdout or "") + "\n=== STDERR ===\n" + (r.stderr or ""), encoding="utf-8")
    p = Q.d_of(s, q) / "delivery.json"
    out = {"slug": s, "quarter": q, "returncode": r.returncode,
           "elapsed_s": round(time.time() - t0, 1), "log": str(log.relative_to(ROOT))}
    if p.exists():
        d = Q.load(p)
        out.update({"pass": d["pass"], "errors": len(d["errors"]), "stats": d["stats"]})
    out["tail"] = (r.stdout or r.stderr or "")[-400:]
    return out


def arg(k, default=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else default


def main():
    plan = pathlib.Path(sys.argv[1])
    us = [tuple(x) for x in json.loads(plan.read_text(encoding="utf-8"))]
    workers, inner = int(arg("--units", 4)), int(arg("--inner", 3))
    rounds = int(arg("--rounds", 3))
    tag = plan.stem
    results = []
    print("SHARD", tag, "units", len(us), "workers", workers, "inner", inner, flush=True)
    for rnd in range(1, rounds + 1):
        todo = [u for u in us if not (Q.d_of(*u) / "delivery.json").exists()] if rnd == 1 else \
               [u for u in us if not (Q.load(Q.d_of(*u) / "delivery.json")["pass"]
                if (Q.d_of(*u) / "delivery.json").exists() else True)]
        if not todo: break
        print("SHARD_ROUND", tag, rnd, "todo", len(todo), flush=True)
        rd = []
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(run, u, inner, rnd > 1, rnd, rounds): u for u in todo}
            for f in as_completed(futs):
                u = futs[f]
                try: r = f.result()
                except Exception as e: r = {"slug": u[0], "quarter": u[1], "error": str(e)}
                rd.append(r); results.append(r)
                print("DONE", r.get("slug"), r.get("quarter"), "pass", r.get("pass"),
                      "errors", r.get("errors"), "rc", r.get("returncode"),
                      "s", r.get("elapsed_s"), flush=True)
                Q.save(LOG / f"results_{tag}.json", sorted(results, key=lambda x: (x["slug"], x["quarter"])))
    c = collections.Counter("pass" if (Q.d_of(*u) / "delivery.json").exists() and Q.load(Q.d_of(*u) / "delivery.json")["pass"] else "fail" for u in us)
    print("SHARD_SUMMARY", tag, dict(c), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
