# Annotated page view: header/section lines + lines hit by facts, with fact tags (col index).
import sys, json, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:/Claude-Workspace/Earnings")
slug, sub = sys.argv[1], sys.argv[2]
pgs = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else None
extra = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
d = json.load(open(ROOT/f"work/extract/{slug}/facts.json", encoding="utf-8"))
def norm(s): return re.sub(r"\s+", "", s)
HDR = re.compile(r"(Months Ended|Year Ended|Years Ended|Quarter Ended|in thousands|in millions|^RMB|^\s*(19|20)\d\d\s*\||^(January|March|June|September|December|Mar|Jun|Sep|Dec)\b.*\||UNAUDITED|CONSOLIDATED|SEGMENT|本报告期|上年同期|年初至|单位[:：]|期末余额|期初余额|本期发生额|上期发生额|本年|上年|分行业|分产品|分地区|分销售模式|^项目|营业收入\s*营业成本|毛利率|本期金额|上期金额|^20\d\d年)", re.I)
files = {}
for i, f in enumerate(d["facts"]):
    if sub not in f["file"] or (pgs and f["page"] not in pgs): continue
    files.setdefault((f["file"], f["page"]), []).append(i)
for (fn, pg), ids in sorted(files.items(), key=lambda x:(x[0][0], x[0][1])):
    t = (ROOT/"work"/"text"/slug/fn).read_text(encoding="utf-8")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    P = {int(parts[i]): parts[i+1] for i in range(1, len(parts)-1, 2)}
    L = P.get(pg, "").split("\n")
    nl = [norm(l) for l in L]
    tags = {}
    for i in ids:
        f = d["facts"][i]
        qn = norm(f["quote"])
        # find start line k such that joined lines from k contain quote
        found = None
        for k in range(len(L)):
            acc = ""
            for j in range(k, min(k+12, len(L))):
                acc += nl[j]
                if qn in acc and (j == k or qn not in "".join(nl[k+1:j+1])):
                    found = (k, j); break
            if found: break
        r = f["raw"]; rn = norm(r)
        tag = f"#{i} {f['m']} {f['q']} {f['kind']} raw={r} x{f['factor']}" + (f" R@{f['restated_in']}" if 'restated_in' in f else "")
        if found:
            k, j = found
            # find the line within range that contains raw and the cell index
            for jj in range(k, j+1):
                if rn in nl[jj]:
                    cells = [norm(c) for c in L[jj].split("|")]
                    pos = [n for n, c in enumerate(cells) if rn in c]
                    tags.setdefault(jj, []).append(tag + f" col{pos}")
                    break
            else:
                tags.setdefault(k, []).append(tag + " (raw not on single line)")
        else:
            tags.setdefault(-1, []).append(tag + " QUOTE NOT FOUND: " + f["quote"][:80])
    print(f"\n######## {fn} p{pg}")
    for t_ in tags.get(-1, []): print("   !! " + t_)
    for k, l in enumerate(L):
        s = l.strip()
        if k in tags or HDR.search(s) or (extra and extra.search(s)) or (s.endswith(":") and len(s) < 60) or (s.endswith("：") and len(s) < 60):
            if k in tags and "|" not in s:
                for kk in range(max(0,k-3), min(len(L),k+4)): print(f"   ~{kk}: {L[kk].strip()[:230]}")
            else:
                if k in tags and k>0 and "|" not in L[k-1]: print(f"   ^{k-1}: {L[k-1].strip()[:120]}")
                print(f"{k:4d}: {s[:230]}")
            for t_ in tags.get(k, []): print("        <== " + t_)
