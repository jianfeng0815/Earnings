"""Replay refreshed fact answers into the sealed answer/checked files, then verify and apply.

The desktop-gateway refresh writes <batch>.refresh.retry2.raw.txt but the driver
process can exit before its checked-file merge. This replays those verbatim model
answers locally through the same stage_facts quote/period/unit checks; nothing is
invented or recomputed. Then a full quarter verify + apply runs for each unit.
"""
import sys, json, pathlib, collections, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def parse(t):
    t = t[t.find("{"):t.rfind("}") + 1]
    # A few model answers contain an invalid JSON escape such as "Profit b\efore";
    # the \e is the model's typo for a newline inside the verbatim quote. Drop
    # just that stray backslash, then reject the answer if it still won't parse.
    t = re.sub(r"\\(?![\"\\/bfnrtu])", "", t)
    return json.loads(t)


def units():
    out = []
    for p in sorted((Q.OUT / "_runs").glob("fix_*.json")):
        out += [tuple(x) for x in json.loads(p.read_text(encoding="utf-8"))]
    return sorted(set(out))


def replay(s, q):
    dd = Q.d_of(s, q)
    d, bs = Q.batches(s, q)
    fresh = sorted((dd / "facts").glob("[0-9][0-9][0-9][0-9].refresh.retry2.raw.txt"))
    changed = 0
    orig = Q.call
    for p in fresh:
        t = p.read_text(encoding="utf-8")
        try: ans = parse(t)
        except json.JSONDecodeError as e:
            print("REPLAY_PARSE_FAIL", s, q, p.name, e, flush=True)
            continue
        i = int(p.name[:4])
        before = len(Q.load(dd / "facts" / f"{i:04d}_checked.json").get("facts", []))
        Q.call = lambda inp, system, dest, tag, attempt=1, a=ans: a
        try: Q.stage_facts(s, q, i, d, bs, "重取")
        finally: Q.call = orig
        after = len(Q.load(dd / "facts" / f"{i:04d}_checked.json").get("facts", []))
        changed += max(0, after - before)
    if changed:
        r = Q.stage_verify(s, q)
        if r["pass"]: Q.apply(s, q)
    fs, cf = Q.all_facts(s, q)
    r = Q.load(dd / "delivery.json")
    return {"slug": s, "quarter": q, "refreshed_batches": len(fresh), "added_checked": changed,
            "facts": len(fs), "conflicts": len(cf), "pass": r["pass"], "errors": len(r["errors"])}


def main():
    us = units()
    print("REPLAY_UNITS", len(us), flush=True)
    rows, c = [], collections.Counter()
    for s, q in us:
        try: r = replay(s, q)
        except Exception as e: r = {"slug": s, "quarter": q, "error": f"{type(e).__name__}: {e}"}
        rows.append(r); c["pass" if r.get("pass") else "fail"] += 1
        print("REPLAY", r, flush=True)
    Q.save(Q.OUT / "_runs" / "results_replay.json", rows)
    print("REPLAY_SUMMARY", dict(c),
          "total_facts", sum(r.get("facts", 0) for r in rows), flush=True)


if __name__ == "__main__":
    main()
