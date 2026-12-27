import json,fitz,re,collections
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
cache={}
def page(fn,p):
    k=(fn,p)
    if k not in cache:
        sub='presentation' if '_presentation_' in fn else 'earnings'
        cache[k]=fitz.open(R+sub+'/'+fn[:-4]+'.pdf')[p-1].get_text('words')
    return cache[k]
out=[]
for i,x in enumerate(f):
    W=page(x['file'],x['page']); raw=x['raw']
    hits=[w for w in W if w[4] in (raw,raw.lstrip('-'),'('+raw.lstrip('-')+')','△'+raw.lstrip('-'))]
    # choose hit: if multiple, record all
    descs=[]
    for h in hits:
        xc=(h[0]+h[2])/2; yc=(h[1]+h[3])/2
        # header words above, overlapping x
        above=[w for w in W if w[3]<=h[1]+0.5 and w[0]<=h[2]+2 and w[2]>=h[0]-2 and h[1]-w[3]<260]
        above.sort(key=lambda w:-w[3])
        hdr=[]
        for w in above:
            t=w[4]
            if re.search(r'^(Q[1-4]|FY\d\d|20\d\d[,:]?|\d\d,|Mar\.|Jun\.|Sep\.|Dec\.|Life-to-date|Forecast|FY\d\d/Q.*|forecast\)?|\(forecast\)|Japan|Americas|Europe|Other|Total|H1|Six|Three|Nine|Year|ended|months|Results)$',t,re.I):
                hdr.append(t)
            if len(hdr)>=6: break
        # nearest FY label above (any x within 140pt left) for KPI grids
        fy=[w for w in W if re.match(r'^FY\d\d$',w[4]) and w[3]<=h[1] and h[1]-w[3]<70 and abs((w[0]+w[2])/2-xc)<150]
        fy=sorted(fy,key=lambda w:(h[1]-w[3],abs((w[0]+w[2])/2-xc)))
        row=' '.join(w[4] for w in W if abs((w[1]+w[3])/2-yc)<3 and w[2]<h[0] and not re.search(r'\d',w[4]))[-40:]
        descs.append(f"[{row}] hdr={'/'.join(hdr)} fy={fy[0][4] if fy else ''}")
    out.append(f"{i} {x['m']} {x['q']} {x['kind']} {raw} f={x['factor']} :: "+' || '.join(descs))
open('work/checks/_tmp/nin_scripts/hdr.txt','w',encoding='utf-8').write('\n'.join(out))
