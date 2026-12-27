import sys, re, json, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path("D:/Claude-Workspace/Earnings")
items = json.load(open(ROOT/"work/extract/nintendo/info.json",encoding="utf-8"))["items"]
a,b = int(sys.argv[1]), int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 1200
norm=lambda s: re.sub(r"\s+"," ",s)
for i in range(a,b):
    it=items[i]
    print(f"\n##### #{i} [{it['q']}] {it['type']} | {it.get('speaker','')} | {it.get('date','')}\nT: {it['text']}")
    if not it.get("file"): print("B:",it.get("basis")); continue
    t=(ROOT/"work/text/nintendo"/it["file"]).read_text(encoding="utf-8")
    parts=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
    d={int(parts[k]):parts[k+1] for k in range(1,len(parts)-1,2)} or {0:t}
    body=norm(d.get(it["page"],t)); q=norm(it["quote"])
    k=body.find(q[:40])
    if k<0: print("!! quote not found"); k=0
    print("CTX:", body[max(0,k-W):k+len(q)+W])
