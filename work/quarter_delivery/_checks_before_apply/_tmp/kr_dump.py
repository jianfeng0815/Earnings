import json,collections,sys
sys.stdout.reconfigure(encoding="utf-8")
d=json.load(open('work/extract/krafton/facts.json',encoding='utf-8'))
for m in d['metrics']: print(json.dumps(m,ensure_ascii=False))
f=d['facts']
print(len(f))
for x in f[:3]: print(json.dumps(x,ensure_ascii=False))
print(collections.Counter(tuple(sorted(x.keys())) for x in f))
c=collections.Counter((x['file'],x['page']) for x in f)
print(len(c))
for k,v in sorted(c.items()): print(k,v)
