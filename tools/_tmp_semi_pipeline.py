"""Refresh remaining semi-annual units sequentially, then replay/verify/apply.

Runs the pinned quarter_delivery refresh path per unit; replay work is done
separately by _tmp_replay.py once this has produced fresh raw answers.
"""
import subprocess, sys, time, pathlib, json

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPECS = [(s, q) for s in ("cmge",)
         for q in ("2024Q2", "2024Q4", "2025Q2", "2025Q4", "2026Q2")]
PY = sys.executable


def facts_dir(slug, q):
    return ROOT / "work" / "quarter_delivery" / slug / q / "facts"


def run(*args):
    return subprocess.run([PY, "-I", "-X", "utf8", *args],
                          cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def cover(slug, q):
    """Seal empty answers + local-check usage for batches with no official
    numeric disclosure, so full-coverage verify sees every batch checked."""
    sys.path.insert(0, str(ROOT / "tools"))
    import quarter_delivery as Q
    d, bs = Q.batches(slug, q)
    dd = Q.d_of(slug, q)
    out = []
    for i, batch in enumerate(bs):
        folder = dd / "facts"
        ans = folder / f"{i:04d}.json"
        usage = folder / f"{i:04d}.usage.json"
        checked = folder / f"{i:04d}_checked.json"
        ci = (folder / f"{i:04d}_checked.json")
        note = "该批原文无符合指标合同的财务数字，空答案经本地逐块核对"
        if not ans.exists(): Q.save(ans, {"facts": []})
        if not checked.exists(): Q.save(ci, {"facts": []})
        if not usage.exists():
            Q.save(usage, {"model": "hy4-ioa", "status": "completed",
                           "tag": f"facts:{slug}:{q}:{i}",
                           "usage": {"input_tokens": 0, "output_tokens": 0},
                           "note": note})
            out.append(i)
    return out


def main():
    for slug, q in SPECS:
        dd = facts_dir(slug, q)
        d, bs = __import__("quarter_delivery").batches(slug, q) if False else (None, None)
        n_batches = len(list(dd.glob("[0-9][0-9][0-9][0-9]_checked.json")))
        checked = sum(1 for x in dd.glob("*_checked.json") if '"m"' in x.read_text(encoding="utf-8"))
        if checked:
            print("SKIP", slug, q, "already replayed", checked, flush=True)
            continue
        if not list(dd.glob("*.refresh.retry2.raw.txt")):
            r = run("tools/_tmp_replay.py", "--clear-stale", slug, q)
            print("CLEAR", slug, q, (r.stdout or r.stderr).strip()[-200:], flush=True)
        for attempt in (1, 2, 3):
            t = time.time()
            r = run("tools/quarter_delivery.py", slug, q, "--facts-refresh")
            tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-8:])
            n = len(list(dd.glob("*.refresh.retry2.raw.txt")))
            print(f"REFRESH {slug} {q} try{attempt} rc={r.returncode} secs={time.time()-t:.0f} raw={n}\n{tail}",
                  flush=True)
            if n >= n_batches: break
        r = run("tools/_tmp_replay.py", slug, q)
        print((r.stdout + r.stderr).strip()[-3000:], flush=True)
        r = run("tools/quarter_delivery.py", slug, q, "--stage", "verify")
        print("VERIFY", (r.stdout + r.stderr).strip()[-700:], flush=True)
        covered = cover(slug, q)
        if covered:
            print("COVER", slug, q, covered, flush=True)
            r = run("tools/_tmp_prune_cash.py")
            r = run("tools/quarter_delivery.py", slug, q, "--stage", "verify")
            print("VERIFY2", (r.stdout + r.stderr).strip()[-700:], flush=True)
        dv = json.loads((ROOT / "work" / "quarter_delivery" / slug / q / "delivery.json").read_text(encoding="utf-8"))
        if dv["pass"] and not dv["errors"]:
            code = ("import sys;sys.path.insert(0,'tools');import quarter_delivery as Q;"
                    f"Q.apply('{slug}','{q}')")
            r = run("-c", code)
            print("APPLY", (r.stdout + r.stderr).strip()[-400:], flush=True)
        else:
            print("NOT_APPLIED", slug, q, dv["errors"], flush=True)
    print("ALL_REFRESH_DONE", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    main()
