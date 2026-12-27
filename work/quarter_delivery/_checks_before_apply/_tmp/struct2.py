import json,sys
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
d=json.load(open(f'work/extract/{s}/facts.json',encoding='utf-8'))['facts']
def prev(q): return f"{int(q[:4])-1}{q[4:]}"
for i,f in enumerate(d):
    fq=f['file'][:6]; ftype=f['file'].split('_')[1]
    if ftype!='earnings': continue
    cells=[c.strip() for c in f['quote'].split('|')]
    idx=[j-1 for j,c in enumerate(cells) if j>0 and f['raw'] in c]
    n=len(cells)-1; ks=f['kind']; q=f['q']; rs=f.get('restated_in')
    if q==fq: side='cur'
    elif q==prev(fq): side='prior'
    else: print(i,'Q-MISMATCH',f['m'],q,fq); continue
    if rs and (rs!=fq or side!='prior'): print(i,'RESTATED flag',f['m'],q,rs,fq,side)
    if side=='prior' and not rs: print(i,'prior-no-restated(info)',f['m'],q,f['file'][:20])
    if ks in('YTD6','YTD9'): exp={4:{'cur':2,'prior':3},8:{'cur':4,'prior':5},2:{'cur':0,'prior':1}}.get(n,{}).get(side)
    else: exp={'cur':0,'prior':1}[side]
    if exp is None or exp not in idx: print(i,'COL',f['m'],q,ks,side,'n',n,'idx',idx,f['quote'][:90].replace('\n',' '))
