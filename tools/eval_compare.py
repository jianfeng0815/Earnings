"""Compare HY eval facts/info against verified answer key.
usage: python -I tools/eval_compare.py <slug>
"""
import sys, json, pathlib, collections, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
QS = ("2026Q1", "2026Q2", "2026Q3")
key = json.loads((ROOT / "work/eval_hy/answer_key.json").read_text(encoding="utf-8"))[slug]
ext = ROOT / "work/eval_hy/extract" / slug

def norm(s):
    return re.sub(r"\s+", "", str(s).replace("（", "(").replace("）", ")").replace("，", ",").replace("−", "-"))

hy = []
for q in QS:
    p = ext / "parts" / f"facts_{q}.json"
    if p.exists():
        rows = json.loads(p.read_text(encoding="utf-8"))
        for f in rows:
            if not f.get("restated_in"):
                hy.append(f)

def k(f):
    return (f["m"], f["q"], f["kind"], norm(f["value"]))

kk = collections.Counter(k(f) for f in key["rows"])
hh = collections.Counter(k(f) for f in hy)
miss = kk - hh
extra = hh - kk
print(f"=== {slug} FACTS ===")
print(f"answer key own facts: {len(key['rows'])} | HY own facts: {len(hy)}")
print(f"exact matches: {sum((kk & hh).values())} | missing: {sum(miss.values())} | extra: {sum(extra.values())}")
if miss:
    print("MISSING (m/q/kind/value):")
    for x, n in sorted(miss.items()):
        print("  ", x, "x" + str(n) if n > 1 else "")
if extra:
    print("EXTRA (m/q/kind/value):")
    for x, n in sorted(extra.items()):
        print("  ", x, "x" + str(n) if n > 1 else "")

# per-metric value mismatch ignoring kind
kv = collections.defaultdict(set)
for r in key["rows"]:
    kv[(r["m"], r["q"])].add(round(float(r["value"]), 6))
hv = collections.defaultdict(set)
for r in hy:
    hv[(r["m"], r["q"])].add(round(float(r["value"]), 6))
allk = sorted(set(kv) | set(hv))
wrong = [(x, sorted(kv[x]), sorted(hv[x])) for x in allk if kv[x] != hv[x]]
print(f"metric-quarter cells with value mismatch (incl. missing/extra): {len(wrong)} / {len(allk)}")
for x, a, b in wrong[:40]:
    print(f"  {x[0]}/{x[1]}: key={a} hy={b}")

# info comparison (item count and text overlap only; quality assessed separately)
print(f"=== {slug} INFO ===")
for q in QS:
    p = ext / "parts" / f"info_{q}.json"
    p0 = ROOT / "work/extract" / slug / "parts" / f"info_{q}.json"
    a = json.loads(p0.read_text(encoding="utf-8")) if p0.exists() else []
    b = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    print(f"  {q}: baseline {len(a)} items | HY {len(b)} items")
