import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; ids=[int(a) for a in sys.argv[2].split(",")]
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
for i in ids:
    x=it[i]
    print(f"#{i} {x['q']} [{x['type']}] sp={x.get('speaker','')} d={x.get('date','')} {x.get('file','')}:{x.get('page','')}")
    print("  T:",x['text'])
    if x.get('quote'): print("  Q:",x['quote'])
    if x.get('basis'): print("  B:",x['basis'])
