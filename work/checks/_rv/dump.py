import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; full=len(sys.argv)>2
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
for i,x in enumerate(it):
    q=x.get("quote") or ""
    print(f"#{i} {x['q']} [{x['type']}] {x.get('product','')} | sp={x.get('speaker','')} | d={x.get('date','')} | {x.get('file','')}:{x.get('page','')}")
    print("   T:",x["text"])
    if q: print("   Q:",q if full else q[:300])
    if x.get("basis"): print("   B:",x["basis"] if isinstance(x["basis"],str) else json.dumps(x["basis"],ensure_ascii=False))
