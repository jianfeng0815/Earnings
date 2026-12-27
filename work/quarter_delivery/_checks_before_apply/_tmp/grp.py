import sys, json, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:/Claude-Workspace/Earnings")
slug, sub, pg = sys.argv[1], sys.argv[2], int(sys.argv[3])
showpage = len(sys.argv) < 5 or sys.argv[4] != "nopage"
d = json.load(open(ROOT/f"work/extract/{slug}/facts.json", encoding="utf-8"))
for i, f in enumerate(d["facts"]):
    if sub in f["file"] and f["page"] == pg:
        r = f.get("restated_in", "")
        print(f"#{i} {f['m']} {f['q']} {f['kind']} raw={f['raw']} x{f['factor']} ={f['value']} {('RESTATED_IN='+str(r)) if r else ''} | {f['quote'][:160]!r}")
if showpage:
    fs = [f for f in sorted((ROOT/"work"/"text"/slug).glob("*.txt")) if sub in f.name]
    t = fs[0].read_text(encoding="utf-8")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    dd = {int(parts[i]): parts[i+1] for i in range(1, len(parts)-1, 2)}
    print("-----PAGE-----"); print(dd.get(pg, "NO SUCH PAGE"))
