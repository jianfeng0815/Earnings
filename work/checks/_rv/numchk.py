import json,sys,re
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; ids=set(int(a) for a in sys.argv[2].split(",")) if len(sys.argv)>2 else None
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
def norm(q): return q.replace(",","")
for i,x in enumerate(it):
    if ids is not None and i not in ids: continue
    src=norm((x.get("quote") or "")+" "+(x.get("basis") or "")); t=x["text"]
    t2=re.sub(r"《[^》]*》","",t)
    miss=[]
    for n in re.findall(r"\d+(?:\.\d+)?",t2):
        if n in src: continue
        f=float(n)
        cands={str(int(f*100)) if f*100==int(f*100) else None, str(f/10), str(int(f*10)) if f*10==int(f*10) else None, str(f*100), str(round(f*100,1)), str(f/100)}
        cands|={c.rstrip('0').rstrip('.') if c and '.' in c else c for c in list(cands)}
        if any(c and c in src for c in cands): continue
        miss.append(n)
    if miss: print(f"#{i} {x['q']} miss={miss} :: {t}")
