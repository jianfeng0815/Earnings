import json,sys,re,pathlib,collections
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
d=json.load(open(f'work/extract/{s}/facts.json',encoding='utf-8'))['facts']
cache={}
def pages(fn):
    if fn not in cache:
        t=pathlib.Path('work/text',s,fn).read_text(encoding='utf-8')
        p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        cache[fn]={int(p[i]):p[i+1] for i in range(1,len(p)-1,2)}
    return cache[fn]
seen=set()
out=collections.defaultdict(list)
for i,f in enumerate(d):
    pg=pages(f['file']).get(f['page'])
    q=f['quote']
    pos=pg.find(q) if pg else -1
    if pos<0:
        out['NOTFOUND'].append(i); continue
    before=pg[:pos]
    # last header lines
    lines=[l for l in before.split('\n') if re.search(r'Three Months|Six Months|Nine Months|Fiscal Year|Years? Ended|by platform|by distribution|by content|recognized|Net Bookings|Net revenue|Revenue, classified|Segment|Total revenue|Three months|Quarter Ended',l,re.I)]
    key=(f['file'],f['page'],f['m'])
    if key in seen: continue
    seen.add(key)
    print(i,f['m'],f['file'][:12],f['file'].split('_')[-1][:8],f['page'],'||',' // '.join(l.strip()[:90] for l in lines[-3:]))
print(out)
