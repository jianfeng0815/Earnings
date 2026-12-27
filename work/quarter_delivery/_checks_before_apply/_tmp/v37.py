import sys, json, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:/Claude-Workspace/Earnings")
slug, sub = sys.argv[1], sys.argv[2]
pgs = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else None
after = int(sys.argv[4]) if len(sys.argv) > 4 else 3
d = json.load(open(ROOT/f"work/extract/{slug}/facts.json", encoding="utf-8"))
def norm(s): return re.sub(r"\s+", "", s)
HDR = re.compile(r"(单位|项目|本报告期|上年同期|年初至|期末余额|期初余额|发生额|本期|上期|本年|上年|分行业|分产品|分地区|分销售模式|营业收入合计|合并资产负债表|合并利润表|现金流量表|主要会计数据|第[一二三四]季度|营业成本\s*$|毛利率|比上年同期|^[一二三四五六七八九十]+、|^（[一二三四五六七八九十]+）|^\d+、)")
files = {}
for i, f in enumerate(d["facts"]):
    if sub not in f["file"] or (pgs and f["page"] not in pgs): continue
    files.setdefault((f["file"], f["page"]), []).append(i)
for (fn, pg), ids in sorted(files.items()):
    t = (ROOT/"work"/"text"/slug/fn).read_text(encoding="utf-8")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    P = {int(parts[i]): parts[i+1] for i in range(1, len(parts)-1, 2)}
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
        tag = f"#{i} {f['m']} {f['q']} {f['kind']} raw={f['raw']} x{f['factor']}" + (f" R@{f['restated_in']}" if 'restated_in' in f else "")
        if not found: tags.setdefault(-1, []).append(tag + " NOTFOUND"); continue
        k, j = found
        # the raw line: last line within quote containing raw
        rl = max([jj for jj in range(k, j+1) if rn in nl[jj]] or [j])
        tags.setdefault(rl, []).append(tag)
        for x in range(k, min(len(L), j+after+1)): show.add(x)
    print(f"\n######## {fn} p{pg}")
    for t_ in tags.get(-1, []): print("  !! " + t_)
    for k, l in enumerate(L):
        s = l.strip()
        if k in show or (HDR.search(s) and len(s) < 80):
            print(f"{k:4d}: {s[:150]}" + ("   <== " + " ; ".join(tags[k]) if k in tags else ""))
