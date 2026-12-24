import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; ids=[int(a) for a in sys.argv[2:]]
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
for i in ids:
    print(f"#{i}", json.dumps(it[i],ensure_ascii=False,indent=0)); print()
