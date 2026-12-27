"""多家并行、一家一季：每家公司-季度一个独立交付单元，逐季给验收结论。

每季都跑 tools/quarter_delivery.py 的完整流程（全量通读 → 全量取数 → 定稿 →
独立复核 → 全量验收）。并行只用于把不同单元排上队，不共享答案、不改写证据、
不拿全库统计代替单季验收。已交付 11 家默认不动。

用法：
  python -I tools/quarter_delivery_run.py --units <workers> --inner <N> [--limit K]
         [--slug a,b] [--quarter 2026Q3] [--bench <xlsx>] [--apply]
         [--recheck] [--rounds N]
  python -I tools/quarter_delivery_run.py --report
"""
import sys, json, pathlib, subprocess, collections, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_material as F
import quarter_delivery as Q

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Q.ROOT
OUT = Q.OUT
LOG = OUT / "_runs"
PY = sys.executable
DRIVER = ROOT / "tools/quarter_delivery.py"


def units(slugs=None, quarter=None):
    out = []
    for s, q in F.list_pairs():
        if slugs and s not in slugs: continue
        if quarter and q != quarter: continue
        if not q.startswith(("2023", "2024", "2025", "2026")): continue
        if s in Q.DELIVERED and not slugs: continue
        try:
            d, bs = Q.batches(s, q)
        except Exception:
            continue
        if not d["n_files"]: continue
        out.append((s, q, d["n_files"], d["n_chars"], len(bs)))
    return out


def run_unit(t, inner, bench=None, do_apply=False, recheck=False, rnd=1, rounds=2):
    s, q = t[0], t[1]
    LOG.mkdir(parents=True, exist_ok=True)
    cmd = [PY, "-I", "-X", "utf8", str(DRIVER), s, q, "--concurrency", str(inner)]
    if bench: cmd += ["--bench", str(bench)]
    if do_apply: cmd += ["--apply"]
    if recheck: cmd += ["--recheck", "--rounds", str(rounds)]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    log = LOG / (f"{s}_{q}.log" if rnd == 1 else f"{s}_{q}.round{rnd}.log")
    log.write_text((r.stdout or "") + "\n=== STDERR ===\n" + (r.stderr or ""), encoding="utf-8")
    p = Q.d_of(s, q) / "delivery.json"
    out = {"slug": s, "quarter": q, "returncode": r.returncode,
           "elapsed_s": round(time.time() - t0, 1), "log": str(log.relative_to(ROOT))}
    if p.exists():
        d = Q.load(p)
        out.update({"pass": d["pass"], "errors": len(d["errors"]), "stats": d["stats"],
                    "bench": d.get("benchmark")})
    out["tail"] = (r.stdout or r.stderr or "")[-400:]
    return out


def report():
    rows = []
    for p in sorted(OUT.glob("*/*/delivery.json")):
        d = Q.load(p)
        rows.append({k: d.get(k) for k in ("slug", "quarter", "pass")} |
                    {"errors": len(d["errors"]), "items": d["stats"].get("items"),
                     "facts": d["stats"].get("facts"), "calls": d["stats"].get("calls"),
                     "chars": d["stats"].get("source_chars")})
    print(json.dumps({"units": len(rows), "pass": sum(bool(r["pass"]) for r in rows), "rows": rows},
                     ensure_ascii=False, indent=1))


def main():
    if "--report" in sys.argv: return report()
    def arg(k, default=None):
        return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else default
    workers = int(arg("--units", 4))
    inner = int(arg("--inner", 2))
    bench = arg("--bench")
    do_apply = "--apply" in sys.argv
    recheck = "--recheck" in sys.argv
    slugs = set(arg("--slug", "").split(",")) - {""} if "--slug" in sys.argv else None
    q = arg("--quarter")
    limit = int(arg("--limit", 0))
    us = units(slugs, q)
    if limit: us = us[:limit]
    print("UNITS", len(us), "workers", workers, "inner", inner, "apply", do_apply, flush=True)
    for u in us[:10]: print(" ", u, flush=True)
    rounds = int(arg("--rounds", 3))
    allr = []
    for rd in range(1, rounds + 1):
        todo = [u for u in us if not (Q.d_of(u[0], u[1]) / "delivery.json").exists()] if rd == 1 else \
              [u for u in us if rd > 1 and not (Q.load(Q.d_of(u[0], u[1]) / "delivery.json")["pass"]
               if (Q.d_of(u[0], u[1]) / "delivery.json").exists() else True)] if recheck else []
        if not todo: break
        print("ROUND", rd, "todo", len(todo), "recheck", recheck and rd > 1, flush=True)
        results = []
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(run_unit, u, inner, bench, do_apply, recheck and rd > 1, rd, rounds): u for u in todo}
            for f in as_completed(futs):
                u = futs[f]
                try:
                    r = f.result()
                except Exception as e:
                    r = {"slug": u[0], "quarter": u[1], "error": f"{type(e).__name__}: {e}"}
                results.append(r)
                print("DONE", r.get("slug"), r.get("quarter"), "pass", r.get("pass"),
                      "errors", r.get("errors"), "rc", r.get("returncode"), "s", r.get("elapsed_s"), flush=True)
                Q.save(OUT / "_runs" / "results.json", sorted(allr + results, key=lambda x: (x["slug"], x["quarter"])))
        allr += results
        if not recheck and all(not r.get("returncode") == 2 for r in results): break
    c = collections.Counter("pass" if x.get("pass") else "fail" for x in allr)
    print("SUMMARY", dict(c), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
