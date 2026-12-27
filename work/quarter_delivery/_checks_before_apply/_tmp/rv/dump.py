import json,sys
sys.stdout.reconfigure(encoding='utf-8')
s=sys.argv[1]; d=json.load(open(f'work/extract/{s}/info.json',encoding='utf-8'))['items']
for a in sys.argv[2:]:
    i=int(a); print(f'#### {s} info#{i}'); print(json.dumps(d[i],ensure_ascii=False,indent=1))
