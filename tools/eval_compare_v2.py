"""Compare v2 eval facts/info against verified answer key.
usage: python -I tools/eval_compare_v2.py <slug>
"""
import sys, json, pathlib, collections, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
QS = ("2026Q1", "2026Q2", "2026Q3")
key = json.loads((ROOT / "work/eval_hy/answer_key.json").read_text(encoding="utf-8"))[slug]
ext = ROOT / "work/eval_hy/extractv2" / slug
hy = []
for q in QS:
    p = ext / "parts" / f"facts_{q}.json"
    if p.exists():
        hy += [f for f in json.loads(p.read_text(encoding="utf-8")) if not f.get("restated_in")]
def k(f): return (f["m"], f["q"], f["kind"], round(float(f["value"]), 6))
kk = collections.Counter(k(f) for f in key["rows"]); hh = collections.Counter(k(f) for f in hy)
miss, extra = kk - hh, hh - kk
print(f"=== {slug} FACTS (v2) ===")
print(f"answer key {len(key['rows'])} | v2 {len(hy)} | exact {sum((kk&hh).values())} | missing {sum(miss.values())} | extra {sum(extra.values())}")
for label, d in (("MISSING", miss), ("EXTRA", extra)):
    if d:
        print(label + ":")
        for x, n in sorted(d.items()): print("  ", x, "x"+str(n) if n>1 else "")
print(f"=== {slug} INFO (v2) ===")
for q in QS:
    p = ext / "parts" / f"info_{q}.json"
    p0 = ROOT / "work/extract" / slug / "parts" / f"info_{q}.json"
    a = json.loads(p0.read_text(encoding="utf-8")) if p0.exists() else []
    b = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    sa = {x["text"] for x in a}; sb = {x["text"] for x in b}
    print(f"  {q}: baseline {len(a)} | v2 {len(b)} | exact-text overlap {len(sa&sb)}")
