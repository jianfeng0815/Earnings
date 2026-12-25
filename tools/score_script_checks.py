"""Score the deterministic evidence_check.py against the 3-company answer key.

usage: python -I tools/score_script_checks.py
"""
import sys, json, pathlib, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
V = ROOT / "work" / "eval_hy" / "verify3"
SLUGS = {"netease": 86, "roblox": 88, "tencent": 79}
out = {"per_slug": {}}
for slug, n in SLUGS.items():
    d = json.loads((V / f"script_{slug}.json").read_text(encoding="utf-8"))
    key = json.loads((ROOT / "work" / "checks" / f"{slug}_verify_info.json").read_text(encoding="utf-8"))
    ks = set()
    kinds = collections.defaultdict(list)
    for x in key["issues"]:
        for m in re.findall(r"info#(\d+)", x["ref"]):
            r = int(m)
            if r < n:
                ks.add(r)
                kinds[r].append(x["kind"])
    fs = collections.defaultdict(list)
    for l in d["lines"]:
        m = re.search(r"info\.json#(\d+)", l)
        if m:
            fs[int(m.group(1))].append(l)
    hit = set(fs) & ks
    bykind = collections.Counter(k for r in ks for k in kinds[r])
    hitkind = collections.Counter(k for r in hit for k in kinds[r])
    out["per_slug"][slug] = {
        "items": d["items"], "flags": d["flags"],
        "flagged_refs": len(fs), "known_issues": len(ks), "caught": len(hit),
        "hit_rate": round(len(hit) / max(1, len(ks)), 3),
        "extra_flags": len(set(fs) - ks),
        "missed": sorted(ks - set(fs)),
        "hits": sorted(hit),
        "hit_by_kind": dict(hitkind), "key_by_kind": dict(bykind),
    }
ks = ["items", "flagged_refs", "known_issues", "caught", "extra_flags"]
out["total"] = {k: sum(v[k] for v in out["per_slug"].values()) for k in ks}
out["total"]["hit_rate"] = round(out["total"]["caught"] / max(1, out["total"]["known_issues"]), 3)
(V / "script_score.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for s, v in out["per_slug"].items():
    print(s, "caught", v["caught"], "/", v["known_issues"], f"({v['hit_rate']:.0%})",
          "flagged refs", v["flagged_refs"], "extra", v["extra_flags"],
          "by kind", {k: f"{v['hit_by_kind'].get(k,0)}/{n}" for k, n in v["key_by_kind"].items()})
print("TOTAL", out["total"])
