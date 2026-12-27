import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
for i,x in enumerate(it):
    print(f"#{i} {x['q']}[{x['type'][:2]}] {x['text']}" + (f" ||sp={x['speaker']}" if x.get('speaker') else ""))
