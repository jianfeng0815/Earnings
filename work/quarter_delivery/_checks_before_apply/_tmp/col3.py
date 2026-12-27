import json,sys,re,pathlib,collections
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('work/extract/sony/facts.json',encoding='utf-8'))['facts']
T={}
def page(fn,pg):
    if fn not in T:
        t=pathlib.Path('work/text/sony/'+fn).read_text(encoding='utf-8')
        parts=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        T[fn]={int(parts[i]):parts[i+1] for i in range(1,len(parts)-1,2)}
    return T[fn][pg]
def fy(q):
    y=int(q[:4])-2000; n=int(q[5]); return (y-1,4) if n==1 else (y,n-1)
dat=re.compile(r'^-?\d[\d,]*\.\d+$|^-?\d{1,3}(,\d{3})+$|^\d+%$')
G=collections.defaultdict(list)
for i,f in enumerate(d):
    if 'Supplemental' in f['file'] and '2026Q3' not in f['file']: G[(f['file'],f['page'],f['m'])].append(i)
bad=0
for k,ids in G.items():
    def toks(i):
        t=d[i]['quote'].split()
        return [x for x in t if dat.match(x) or (k[2]=='mau' and re.fullmatch(r'\d{2,3}',x) and int(x)>=50)]
    long_=max(ids,key=lambda i:len(toks(i)))
    L=toks(long_)
    pg=page(k[0],k[1]); first=int(re.findall(r'FY(\d\d)',pg[:600])[0])
    per=4 if k[2]=='mau' else 5
    for i in ids:
        y,qn=fy(d[i]['q']); idx=per*(y-first)+qn-1
        raw=d[i]['raw']
        if idx>=len(L) or L[idx].replace('%','')!=raw.replace('%',''):
            bad+=1;print('BAD',i,d[i]['m'],d[i]['q'],raw,idx,len(L),L[idx] if idx<len(L) else None)
    # longest row must end at expected too and begin at col0 -> check that row length equals idx+... skip
print('bad',bad,len(G))
