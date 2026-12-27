"""Finish the residual checks and consolidations left by completed shards.

A shard builds its work list once, so a check whose quarter became writable
after that moment is not in its list. This pass picks up exactly those missing
files, using the same one-file-per-call rule, and consolidates quarters whose
checks are now complete.

Usage: python -I tools/full_residual.py [workers] [shards, e.g. 0,2,3]
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_highlights as H
import full_highlights_run as R
import full_highlights_finish as F

OUT = H.OUT


def pairs_for(shards):
    return [p for i, p in enumerate(R.pairs()) if i % 4 in shards]


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    shards = {int(x) for x in sys.argv[2].split(",")} if len(sys.argv) > 2 else {0, 1, 2, 3}
    pairs = pairs_for(shards)
    checks = []
    for s, q in pairs:
        for i, _ in enumerate(H.batches(s, q)[1]):
            p = OUT / s / q / "check" / f"{i:04d}.json"
            if not p.exists():
                checks.append(("check", s, q, i))
    print("RESIDUAL CHECKS", len(checks), flush=True)
    if checks:
        F.pool(checks, F.one_check, workers, "RK")
    syn = []
    for s, q in pairs:
        if (OUT / s / q / "final_items.json").exists():
            continue
        exp = [OUT / s / q / "check" / f"{i:04d}.json"
               for i, _ in enumerate(H.batches(s, q)[1])]
        if all(p.exists() for p in exp):
            syn.append((s, q))
    print("RESIDUAL SYNTH", len(syn), flush=True)
    if syn:
        F.pool(syn, F.one_synth, min(workers, 8), "RS")
    H.cmd_status()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
