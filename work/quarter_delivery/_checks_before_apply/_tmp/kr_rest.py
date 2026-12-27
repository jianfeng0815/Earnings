import json,sys
sys.stdout.reconfigure(encoding="utf-8")
f=json.load(open('work/extract/krafton/facts.json',encoding='utf-8'))['facts']
prim={(x['m'],x['q'],x['kind']):(i,x) for i,x in enumerate(f) if not x.get('restated_in')}
for i,x in enumerate(f):
    r=x.get('restated_in')
    if not r: continue
    k=(x['m'],x['q'],x['kind'])
    if k not in prim: print('NOPRIM',i,k,r,x['value']); continue
    j,p=prim[k]
    if abs(p['value']-x['value'])>1e-6: print('DIFF',i,k,r,x['value'],'vs prim',j,p['value'],p['file'][:30])
