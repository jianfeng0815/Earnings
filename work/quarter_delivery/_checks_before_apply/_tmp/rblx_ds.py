import pymupdf,sys,json,re
sys.stdout.reconfigure(encoding="utf-8")
d=pymupdf.open(r'D:\Antigravity-workspace\Earnings\cache\raw_docs\roblox\presentation\2026Q3_presentation_Roblox_Q3_2026_Investor_Data_Sheet.pdf')
cols=['2024Q1','2024Q2','2024Q3','2024Q4','FY24','2025Q1','2025Q2','2025Q3','2025Q4','FY25','2026Q1','2026Q2','2026Q3']
hx=[271,310,349,387,427,473,512,551,590,627,675,714,753]
def grids():
  G={}
  for pn in range(5):
    ws=d[pn].get_text('words'); rows={}
    for w in ws: rows.setdefault(round(w[3]/2.5),[]).append(w)
    L=[]
    for k in sorted(rows):
      r=sorted(rows[k],key=lambda w:w[0])
      lab=' '.join(w[4] for w in r if w[0]<250)
      cells={}
      for w in r:
        if w[0]>=250:
          x=(w[0]+w[2])/2-11
          c=min(range(13),key=lambda i:abs(hx[i]-x)); cells[cols[c]]=w[4]
      L.append((lab,cells))
    G[pn+1]=L
  return G
G=grids()
def row(p,start,nth=1,exact=False):
  n=0
  for lab,c in G[p]:
    if (lab==start if exact else lab.startswith(start)):
      n+=1
      if n==nth: return c
  raise Exception((p,start,nth))
R={}
for m,s in dict(rev='Revenue',cor='Cost of revenue',devex='Developer exchange fees',infra_ts='Infrastructure and trust',rd='Research',ga='General',sm='Sales',opex_total='Total costs',opinc='Loss from operations',ni_cons='Consolidated net loss',ni='Net loss attributable to common',sbc='Stock-based',adj_ebitda='Adjusted EBITDA').items(): R[(1,m)]=row(1,s)
R[(1,'sbc')]=row(1,'Stock-based'); 
R[(2,'bookings')]=row(2,'Bookings',1,True)
for i,g in enumerate(['us','eu','apac','row']):
  lab=['US & Canada','Europe','APAC','ROW'][i]
  R[(2,'rev_'+g)]=row(2,lab,1,True); R[(2,'bk_'+g)]=row(2,lab,3,True)
  R[(3,'dau_'+g)]=row(3,lab,1,True); R[(3,'hrs_'+g)]=row(3,lab,3,True)
  R[(4,'abpdau_'+g)]=row(4,lab,1,True)
R[(3,'dau')]=row(3,'Total DAUs⁽¹⁾'); R[(3,'hours')]=row(3,'Total Hours Engaged',1,True)
R[(4,'abpdau')]=row(4,'Total ABPDAU',1,True); R[(4,'mup')]=row(4,'Average Monthly Unique Payers',1,True); R[(4,'abpmup')]=row(4,'Average Bookings per Monthly')
R[(5,'cfo')]=row(5,'Net cash and cash equivalents provided by operating activities⁽ᴬ⁾'); R[(5,'fcf')]=row(5,'Free cash flow'); R[(5,'headcount')]=row(5,'Ending headcount'); R[(5,'shares_out')]=row(5,'Shares of Class A and Class B')
def num(s):
  s=s.replace('$','').replace('~','').replace(',','')
  neg=s.startswith('(') or s.startswith('-')
  s=s.strip('()')
  return -float(s) if neg else float(s)
x=json.load(open('work/extract/roblox/facts.json',encoding='utf-8'))['facts']
bad=[];n=0
for i,f in enumerate(x):
  if 'Data_Sheet' not in f['file']: continue
  n+=1
  key=(f['page'],f['m'])
  if key not in R and f['m']=='eps': 
    exp={'2024Q1':-.43,'2024Q2':-.32,'2024Q3':-.37,'2024Q4':-.33,'FY24':-1.44,'2025Q1':-.32,'2025Q2':-.41,'2025Q3':-.37,'2025Q4':-.45,'FY25':-1.54,'2026Q1':-.35,'2026Q2':-.26,'2026Q3':-.32}
    g=exp[f['q']] if f['kind']=='Q' else exp['FY'+f['q'][2:4]]
    if abs(g-f['value'])>1e-9: bad.append((i,f['m'],f['q'],f['value'],g))
    continue
  c=R[key]
  col=f['q'] if f['kind']=='Q' else ('FY'+f['q'][2:4])
  if f['kind']=='PIT': col=f['q']
  if col not in c: bad.append((i,f['m'],f['q'],f['kind'],'nocell')); continue
  g=num(c[col])
  if f['m'] in('capex',) : pass
  if abs(g-f['value'])>1e-9: bad.append((i,f['m'],f['q'],f['kind'],f['raw'],f['value'],g))
print(n,len(bad));
for b in bad: print(b)

print('---- cross')
DS={}
for i,f in enumerate(x):
  if 'Data_Sheet' in f['file']: DS[(f['m'],f['q'],f['kind'])]=f['value']
# FY values from grid
fy={}
for (p,m),c in R.items():
  for k in ('FY24','FY25'):
    if k in c and m not in('headcount','shares_out'):
      try: fy[(m,'20'+k[2:]+'Q4','YTD12')]=num(c[k])
      except: pass
fy[('bookings','2024Q4','YTD12')]=4369;fy[('bookings','2025Q4','YTD12')]=6788
for k in [('def_rev_chg','2024Q4','YTD12'),('def_rev_chg','2025Q4','YTD12'),('def_rev_chg','2023Q4','YTD12')]:pass
ct=0;issues=[]
nums=lambda s:re.findall(r'\(?\$?\s?\d[\d,]*\.?\d*\)?',s)
for i,f in enumerate(x):
  if 'Data_Sheet' in f['file']: continue
  m,q,k,v=f['m'],f['q'],f['kind'],f['value']
  ref=None
  if k=='Q': ref=DS.get((m,q,'Q'))
  elif k=='YTD12': ref=fy.get((m,q,'YTD12'))
  elif k=='PIT' and m=='cash_inv': ref=DS.get((m,q,'PIT'))
  elif k=='PIT' and m=='shares_out': ref=DS.get((m,q,'PIT'))
  if ref is None: 
    issues.append((i,'noref',m,q,k,v)); continue
  tol=0.51 if m not in('eps','dau','hours','mup','abpmup','cash_inv') else 0.06
  if m=='eps': tol=0.0051
  if m=='cash_inv': tol=0.051
  if m in('dau','hours','mup'): tol=0.51 if f['raw'].count('.')==0 else 0.051
  if m=='abpmup': tol=0.011
  sv=v
  if abs(sv-ref)>tol: issues.append((i,'MISMATCH',m,q,k,v,ref,f['file'][:6]))
  else: ct+=1
print(ct,len(issues))
for s in issues: print(s)

print('---- extra')
dr={}
for k,c in [('def_rev_chg',row(1,'Change in deferred revenue'))]:
  for col,v in c.items(): dr[col]=num(v)
for i,f in enumerate(x):
  if f['m']=='def_rev_chg' and 'Data_Sheet' not in f['file']:
    col=f['q'] if f['kind']=='Q' else 'FY'+f['q'][2:4]
    if col in dr and abs(dr[col]-f['value'])>0.51: print('DRC',i,f['q'],f['kind'],f['value'],dr[col])
  if f['m']=='shares_out' and f['kind']=='PIT':
    r=DS.get(('shares_out',f['q'],'PIT'))
    if r and abs(r-f['value'])>0.51: print('SH',i,f['q'],f['value'],r)
  if f['m']=='cash_inv' and 'Data_Sheet' not in f['file']:
    r=DS.get(('cash_inv',f['q'],'PIT'))
    if r and abs(r-f['value'])>0.051: print('CI',i,f['q'],f['value'],r)
