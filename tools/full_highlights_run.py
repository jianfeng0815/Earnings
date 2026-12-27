"""Drive the complete-material highlight pipeline with one worker per task.

Read batches for all tier-2 company-quarters are sharded by (index modulo N),
so several workers can run at once without two workers writing one file.
Each batch is read once, each quarter is written once, each batch is checked
once, and each quarter is consolidated once. No file is overwritten.

Usage: python -I tools/full_highlights_run.py <workers> <shard> <N>
"""
import sys, json, pathlib, subprocess, threading, time, collections, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_material as F
import full_highlights as H

ROOT = F.ROOT
OUT = F.LEDGER
PY = sys.executable
DRIVER = ROOT / "tools/full_highlights.py"


def run(args):
    return subprocess.run([PY, "-I", "-X", "utf8", str(DRIVER)] + args,
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def pairs():
    return [(s, q) for s, q in F.list_pairs()
            if s in H.TIER2 and q.startswith(("2024", "2025", "2026"))]


def tasks(shard, n):
    ps = pairs()
    out = []
    for s, q in ps:
        _, bs = H.batches(s, q)
        for i in range(len(bs)):
            if i % n == shard:
                out.append(("read", s, q, i))
                out.append(("check", s, q, i))
    return out


def dependencies(kind, s, q, i=None):
    d = OUT / s / q
    if kind == "check":
        return [(H.expected_read_files(s, q)[j], f"read {s} {q} {j}") for j in
                range(len(H.batches(s, q)[1]))] + [
                   (d / "items_checked.json", f"write {s} {q}")]
    return []


def ready(task, shard, n):
    kind, s, q, i = task
    d = OUT / s / q
    if kind == "read":
        return not (d / "read" / f"{i:04d}.json").exists()
    if kind == "check":
        if i % n != shard: return False
        if (d / "check" / f"{i:04d}.json").exists(): return False
        if not (d / "items_checked.json").exists(): return False
        return all(p.exists() for p in H.expected_read_files(s, q))
    return False


def main():
    workers, shard, n = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
    alltasks = tasks(shard, n)
    print("START", "workers", workers, "shard", shard, "n", n, "tasks", len(alltasks), flush=True)
    # Phase A: all reads for this shard, with a bounded pool.
    reads = [t for t in alltasks if t[0] == "read" and ready(t, shard, n)]
    print("READS", len(reads), flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run, ["read", t[1], t[2], str(t[3]), str(n)]): t for t in reads}
        for f in as_completed(futs):
            t = futs[f]
            try:
                r = f.result()
                if r.returncode: print("READ_ERR", t, r.stderr[-300:], flush=True)
            except Exception as e:
                print("READ_EXC", t, e, flush=True)
    # Phase B: quarters whose every read for this shard is done become writable.
    # Writes are assigned to shard 0 only (one writer per quarter).
    if shard == 0:
        ps = pairs()
        todo = []
        for s, q in ps:
            if (OUT / s / q / "items_checked.json").exists(): continue
            if all(p.exists() for p in H.expected_read_files(s, q)): todo.append((s, q))
        print("WRITES", len(todo), flush=True)
        with ThreadPoolExecutor(max_workers=min(workers, 4)) as ex:
            futs = {ex.submit(run, ["write", s, q]): (s, q) for s, q in todo}
            for f in as_completed(futs):
                try:
                    r = f.result()
                    if r.returncode: print("WRITE_ERR", futs[f], r.stderr[-300:], flush=True)
                except Exception as e:
                    print("WRITE_EXC", futs[f], e, flush=True)
    else:
        print("WRITES skipped (shard 0 only)", flush=True)
    # Phase C: checks, each after its quarter's write exists.
    checks = [t for t in alltasks if t[0] == "check" and ready(t, shard, n)]
    print("CHECKS", len(checks), flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run, ["check", t[1], t[2], str(t[3]), str(n)]): t for t in checks}
        for f in as_completed(futs):
            try:
                r = f.result()
                if r.returncode: print("CHECK_ERR", futs[f], r.stderr[-300:], flush=True)
            except Exception as e:
                print("CHECK_EXC", futs[f], e, flush=True)
    print("DONE", flush=True)
    H.cmd_status()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
