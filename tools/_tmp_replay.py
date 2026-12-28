"""Replay fresh HY4 answers into sealed checked files (refresh bug workaround)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

def replay(slug, q):
    d, bs = Q.batches(slug, q)
    dd = Q.d_of(slug, q)
    total = 0
    for i in range(len(bs)):
        p = dd / "facts" / f"{i:04d}.refresh.retry2.raw.txt"
        if not p.exists(): continue
        txt = p.read_text(encoding="utf-8")
        a, z = txt.find("{"), txt.rfind("}")
        ans = json.loads(txt[a:z+1])
        if not ans.get("facts"): continue
        orig = Q.call
        Q.call = lambda inp, system, dest, tag, attempt=1, _a=ans: _a
        try:
            Q.stage_facts(slug, q, i, d, bs, "重取")
        finally:
            Q.call = orig
        n = len(Q.load(dd / "facts" / f"{i:04d}_checked.json").get("facts", []))
        total += n
        print("REPLAY", slug, q, i, "fresh", len(ans.get("facts", [])), "checked", n, flush=True)
    fs, conflicts = Q.all_facts(slug, q)
    print("REPLAY_SUM", slug, q, "checked_total", total, "merged", len(fs), "conflicts", len(conflicts), flush=True)
    for c in conflicts: print("  CONFLICT", c, flush=True)
    return fs, conflicts

def clear_stale(slug, q):
    """Remove other units' pre-contract sealed answers so --facts-refresh
    re-reads the official blocks instead of short-circuiting on empty files."""
    d, bs = Q.batches(slug, q)
    dd = Q.d_of(slug, q)
    n = 0
    for i in range(len(bs)):
        if not Q.fact_blocks(bs[i]): continue
        p = dd / "facts" / f"{i:04d}.json"
        if p.exists() and not Q.load(p).get("facts"):
            p.unlink(); n += 1
    return n

if __name__ == "__main__":
    if sys.argv[1] == "--clear-stale":
        print("CLEAR", sys.argv[2], sys.argv[3], clear_stale(sys.argv[2], sys.argv[3]))
    else:
        replay(sys.argv[1], sys.argv[2])
