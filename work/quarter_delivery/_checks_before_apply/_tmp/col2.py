import json,sys,re,pathlib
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
    y=int(q[:4])-2000; n=int(q[5])
    return (y-1,4) if n==1 else (y,n-1)
dat=re.compile(r'^-?\d[\d,]*\.\d+$|^-?\d{1,3}(,\d{3})+$|^\d+%$|^N/A$')
bad=0;n=0
for i,f in enumerate(d):
    fn=f['file']
    if 'Supplemental' not in fn or '2026Q3' in fn: continue
    pg=page(fn,f['page'])
    fys=[int(x) for x in re.findall(r'FY(\d\d)',pg[:600])]
    first=fys[0] if fys else None
    toks=f['quote'].split()
    dt=[t for t in toks if dat.match(t) or (f['m']=='mau' and re.match(r'^\d{2,3}$',t) and int(t)>=50)]
    y,qn=fy(f['q'])
    idx=5*(y-first)+qn-1
    ok=(len(dt)==idx+1) and dt[-1].replace('%','')==f['raw'].replace('%','')
    n+=1
    if not ok:
        bad+=1;print(i,f['m'],f['q'],f['file'][:6],'first',first,'idx',idx,'got',len(dt),'|',f['quote'][:150])
print(n,bad)
