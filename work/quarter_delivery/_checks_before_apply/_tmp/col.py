import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('work/extract/sony/facts.json',encoding='utf-8'))['facts']
num=re.compile(r'^-?[\d,]*\.?\d+%?$|^N/A$')
def fy(q):
    y=int(q[:4])-2000; n=int(q[5])
    return (y-1,4) if n==1 else (y,n-1)
for i,f in enumerate(d):
    if 'Supplemental' not in f['file'] or f['kind']!='Q' and f['kind']!='PIT': continue
    if '2026Q3' in f['file']: continue
    q=f['quote']; toks=q.split()
    # strip label: take tokens from the first token that is a numeric w/ comma or decimal or %, else after label
    # tokens numeric
    nt=[t for t in toks if num.match(t)]
    print(i,f['m'],f['q'],f['file'][:6],fy(f['q']),len(nt),'|',' '.join(nt))
