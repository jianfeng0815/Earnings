import json,sys,re
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]
d=json.load(open(f'work/extract/{s}/facts.json',encoding='utf-8'))['facts']
def prev(q): return f"{int(q[:4])-1}{q[4:]}"
bad=[]
for i,f in enumerate(d):
    fq=f['file'][:6]; ftype=f['file'].split('_')[1]
    cells=[c.strip() for c in f['quote'].split('|')]
    if len(cells)<2 or ftype!='earnings' : continue
    idx=[j for j,c in enumerate(cells) if f['raw'] in c]
    n=len(cells)-1  # data cols (first is label)
    j=idx[0]-1 if idx else None
    exp=None
    ks=f['kind']; q=f['q']
    rs=f.get('restated_in')
    if rs and rs!=fq: bad.append((i,'restated_in!=file q',fq,rs))
    if rs is None and q!=fq and prevFlag if False else False: pass
    if q==fq: ex_prior=False
    elif q==prev(fq): ex_prior=True
    else: bad.append((i,'q not fq/prev',fq,q)); continue
    if ex_prior and not rs: pass
    # column expectation by n
    if n==4 and ks in('Q','YTD6','YTD9') or (n==4 and 'Release' in f['file']):
        exp = {0:('cur','Q'),1:('prior','Q'),2:('cur','Y'),3:('prior','Y')}.get(j)
    elif n==8:
        exp = {0:('cur','Q'),1:('prior','Q'),4:('cur','Y'),5:('prior','Y')}.get(j)
    elif n==2: exp={0:('cur','Q'),1:('prior','Q')}.get(j)
    elif n==3: exp={0:('cur','Q'),1:('prior','Q')}.get(j) if ks!='PIT' else None
    if exp:
        cur=(not ex_prior); isQ = ks=='Q'
        if (exp[0]=='cur')!=cur or (exp[1]=='Q')!=isQ:
            bad.append((i,'colmismatch',f['m'],q,ks,j,n,f['quote'][:60]))
    else:
        bad.append((i,'unchecked',f['m'],q,ks,j,n,f['quote'][:50]))
for b in bad: print(b)
