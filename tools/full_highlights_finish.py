"""Run the completed-read quarters through writing and independent checking.

One writer per company-quarter, one checker per original batch, one
consolidation call per quarter. This is meant to run repeatedly while the
read shards are still finishing; it only picks up work whose inputs exist and
never overwrites an existing answer.

Usage: python -I tools/full_highlights_finish.py <workers>
"""
import sys, pathlib, collections, json
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_highlights as H
import full_highlights_run as R

OUT = H.OUT


def one_write(t):
    return t, R.run(["write", t[0], t[1]])


def one_check(t):
    kind, s, q, i = t
    return t, R.run(["check", s, q, str(i), "1"])


def one_synth(t):
    return t, R.run(["check", t[0], t[1]])


def pool(tasks, fn, workers, label):
    ok = err = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, t): t for t in tasks}
        for f in as_completed(futs):
            t = futs[f]
            try:
                r = f.result()[1]
                if r.returncode:
                    err += 1
                    print(label + "_ERR", t, r.stderr[-250:], flush=True)
                else: ok += 1
            except Exception as e:
                err += 1; print(label + "_EXC", t, e, flush=True)
    print(label, "ok", ok, "err", err, flush=True)


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    pairs = R.pairs()
    # Phase B: write once for each quarter whose full read is complete.
    # A few dense legacy batches could not be answered in one call; read
    # those as smaller pieces before the write step.
    for s, q in pairs:
        if all(p.exists() for p in H.expected_read_files(s, q)): continue
        parts = H.read_missing(s, q)
        if parts:
            dest = H.expected_read_files(s, q)
            for p in dest:
                if p.exists(): continue
                # The original batch is now covered by its sub-batch files.
                # Keep the check/read contract honest by writing a completion
                # marker only when all of its pieces exist (see ready_check).
    writes = [(s, q) for s, q in pairs
              if R.read_complete(s, q)
              and not (OUT / s / q / "items_checked.json").exists()]
    print("WRITES", len(writes), flush=True)
    if writes: pool(writes, one_write, min(workers, 8), "W")
    # Phase C: one independent checker per batch; file name numbered by batch.
    checks = []
    for s, q in pairs:
    checks = []
    for s, q in pairs:
        if not (OUT / s / q / "items_checked.json").exists(): continue
        for i, _ in enumerate(H.batches(s, q)[1]):
            p = OUT / s / q / "check" / f"{i:04d}.json"
            if not p.exists(): checks.append(("check", s, q, i))
    print("CHECKS", len(checks), flush=True)
    if checks: pool(checks, one_check, workers, "K")
    # Phase D: consolidate after every check for that quarter exists.
    syn = []
    for s, q in pairs:
        if not (OUT / s / q / "items_checked.json").exists(): continue
        if (OUT / s / q / "final_items.json").exists(): continue
    syn = []
    for s, q in pairs:
        if not (OUT / s / q / "items_checked.json").exists(): continue
        if (OUT / s / q / "final_items.json").exists(): continue
        exp = [OUT / s / q / "check" / f"{i:04d}.json" for i, _ in enumerate(H.batches(s, q)[1])]
        if all(p.exists() for p in exp): syn.append((s, q))
    print("SYNTH", len(syn), flush=True)
    if syn: pool(syn, one_synth, min(workers, 8), "S")
    H.cmd_status()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
