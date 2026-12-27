import sys, json, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:/Claude-Workspace/Earnings")
slug, sub = sys.argv[1], sys.argv[2]
pgs = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else None
ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 2
full = len(sys.argv) > 5 and sys.argv[5] == "full"
d = json.load(open(ROOT/f"work/extract/{slug}/facts.json", encoding="utf-8"))
def norm(s): return re.sub(r"\s+", "", s)
HDR = re.compile(r"(单位|人民币|百万元|亿元|截至|三个月|六个月|九个月|十二个月|未经审计|经审计|同比|环比|季度|年度|\bmonths?\b|€m|million|Q[1-4]|H[12]|FY|9M|six|nine|three|full.year|restated|IFRS|%|In millions|Euro)", re.I)
files = {}
for i, f in enumerate(d["facts"]):
    if sub not in f["file"] or (pgs and f["page"] not in pgs): continue
    files.setdefault((f["file"], f["page"]), []).append(i)
for (fn, pg), ids in sorted(files.items()):
    t = (ROOT/"work"/"text"/slug/fn).read_text(encoding="utf-8")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    P = {int(parts[i]): parts[i+1] for i in range(1, len(parts)-1, 2)} if pg else {0: t}
    L = P.get(pg, "").split("\n"); nl = [norm(l) for l in L]
    tags = {}; show = set()
    for i in ids:
        f = d["facts"][i]; qn = norm(f["quote"]); rn = norm(f["raw"])
        found = None
        for k in range(len(L)):
            acc = ""
            for j in range(k, min(k+15, len(L))):
                acc += nl[j]
                if qn in acc: found = (k, j); break
            if found: break
        tag = f"#{i} {f['m']} {f['q']} {f['kind']} {f['raw']}x{f['factor']}" + (f" R@{f['restated_in']}" if 'restated_in' in f else "")
        if not found: tags.setdefault(-1, []).append(tag + " NOTFOUND q=" + f['quote'][:100]); continue
        k, j = found
        rl = max([jj for jj in range(k, j+1) if rn in nl[jj]] or [j])
        tags.setdefault(rl, []).append(tag)
        for x in range(max(0,k-ctx), min(len(L), j+ctx+1)): show.add(x)
    print(f"\n######## {fn} p{pg} ({len(ids)} facts)")
    for t_ in tags.get(-1, []): print("  !! " + t_)
    last=-5
    for k, l in enumerate(L):
        s = l.strip()
        if not s: continue
        if full or k in show or (HDR.search(s) and len(s) < 120):
            if k != last+1: pass
            print(f"{k:4d}: {s[:170]}" + ("   <== " + " ; ".join(tags[k]) if k in tags else ""))
            last=k
