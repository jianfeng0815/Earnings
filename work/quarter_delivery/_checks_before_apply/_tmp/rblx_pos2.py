import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
x=json.load(open('work/extract/roblox/facts.json',encoding='utf-8'))['facts']
out=[]
for i,f in enumerate(x):
  if any(s in f['file'] for s in('Data_Sheet','Supplemental','transcript')): continue
  if f['m'] in('dau','hours','mup','abpmup','cash_inv'): continue
  qt=re.sub(r'\(\d\)(\(\d\))?','',f['quote'])
  qt=re.sub(r'authorized as of .*?, 20\d\d, ','',qt) if f['m']=='shares_out' else qt
  qt=re.sub(r'5,000,000 authorized','',qt)
  qt=re.sub(r'(as of|and)\s+\w+ \d+, 20\d\d','',qt)
  toks=[re.sub(r'[\s$()]','',s) for s in re.findall(r'\(?\s*\$?\s*\d[\d,\.]*\s*\)?',qt)]
  raw=re.sub(r'[\s$()]','',f['raw'])
  fq=f['file'][:6]; k=f['kind']; m=f['m']
  idx=toks.index(raw) if raw in toks else -1
  pres='presentation' in f['file']
  # determine expected position
  if pres: exp = (0 if f['q']==fq else (1 if k=='Q' else None))
  if not pres:
    if m.startswith('rev_') and k=='Q': # val, pct, prior, pct
      exp=0 if f['q']==fq else 2
    elif k=='YTD12' and m.startswith('rev_'):
      exp=0 if f['q']==fq else 2
    elif k=='YTD12': exp=0 if f['q']==fq else 1
    else: exp=0 if f['q']==fq else 1
  if pres and k=='YTD12': exp=2 if f['q']==fq else 3
  if pres and k=='Q' and len(toks)==4: exp=0 if f['q']==fq else 1
  if idx!=exp and not (k=='PIT'): out.append((i,m,f['q'],k,fq,idx,exp,toks[:6]))
for o in out: print(o)
print(len(out))
