import json,sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; ms=set(sys.argv[2].split(','))
d=json.load(open(f'work/extract/{s}/facts.json',encoding='utf-8'))['facts']
cache={}
def pages(fn):
    if fn not in cache:
        t=pathlib.Path('work/text',s,fn).read_text(encoding='utf-8')
        p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        cache[fn]={int(p[i]):p[i+1] for i in range(1,len(p)-1,2)}
    return cache[fn]
seen=set()
for i,f in enumerate(d):
    if f['m'] not in ms: continue
    k=(f['file'],f['page'],f['m'])
    if k in seen: continue
    seen.add(k)
    pg=pages(f['file'])[f['page']]; pos=pg.find(f['quote'])
    b=pg[max(0,pos-int(sys.argv[3])):pos].replace('\n',' / ')
    print(i,f['m'],f['file'][:6],f['file'].split('_')[-1][:6],f['page'],'>>',b[-int(sys.argv[3]):],'<<',f['quote'][:70].replace('\n',' '))
