import sys,json
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
d=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))
for i,x in enumerate(d["items"]):
    print(i,x["q"],x["type"],x["text"],"|",x.get("basis","")[:0])
