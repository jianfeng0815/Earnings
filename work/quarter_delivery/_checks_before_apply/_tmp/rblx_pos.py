import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
d=json.load(open('work/extract/roblox/facts.json',encoding='utf-8'))
print(d['metrics'] if isinstance(d['metrics'],dict) and len(str(d['metrics']))<3000 else str(d['metrics'])[:2500])
x=d['facts']
bad=[]
for i,f in enumerate(x):
  if 'Data_Sheet' in f['file'] or 'Supplemental' in f['file'] or 'transcript' in f['file']: continue
  fq=f['file'][:6]
  q=f['q']
  t=re.sub(r'\([\d]+\)','',f['quote'])   # footnotes? crude
  toks=re.findall(r'\(?\s*\$?\s*[\d][\d,\.]*\s*\)?',f['quote'])
  toks=[re.sub(r'[\s$()]','',s) for s in toks]
  raw=re.sub(r'[\s$()]','',f['raw'])
  if f['m'] in('rev_us','rev_eu','rev_apac','rev_row'): 
    pass
  idx=[j for j,s in enumerate(toks) if s==raw]
  bad.append((i,f['m'],q,f['kind'],fq,idx,len(toks))) 
import collections
# expected idx: current-quarter fact -> first matching; restated -> prior
print(len(bad))
for b in bad:
  i,m,q,k,fq,idx,n=b
  f=x[i]
  cur = (q==fq and not f.get('restated_in')) or (k=='PIT' and q==fq) 
  if f.get('restated_in'):
    # prior-year value should be second numeric (idx1 for flows; rev_ region idx2)
    exp=1 if not m.startswith('rev_') else 2
    if m.startswith('rev_') and fq in('2024Q4','2025Q4'): exp=2
    ok = (exp in idx) or (1 in idx)
  else:
    ok = 0 in idx or (k=='YTD12' and 0 in idx)
  if not ok: print('CHECK',b,f['quote'][:90].replace('\n',' '))
