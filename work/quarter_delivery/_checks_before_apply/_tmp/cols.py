import json,sys,re,pathlib,collections
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
R=pathlib.Path('.')
d=json.load(open(f'work/extract/{s}/facts.json',encoding='utf-8'))['facts']
cache={}
def pages(fn):
    if fn not in cache:
        t=(R/'work/text'/s/fn).read_text(encoding='utf-8')
        p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        cache[fn]={int(p[i]):p[i+1] for i in range(1,len(p)-1,2)}
    return cache[fn]
g=collections.defaultdict(list)
for i,f in enumerate(d):
    pass
    q=f['quote']
    cells=[c.strip() for c in q.split('|')]
    # index of raw
    idx=[j for j,c in enumerate(cells) if f['raw'] in c]
    ftype=f['file'].split('_')[1]+':'+f['file'].split('_')[-1][:12]
    key=(f['m'],ftype,f['kind'],'R' if f.get('restated_in') else '-',len(cells),tuple(idx),cells[0][:40])
    g[key].append(i)
for k,v in sorted(g.items(),key=lambda x:(x[0][0],x[0][1])):
    print(k,len(v),v[:6])
