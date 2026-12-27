import pymupdf,sys,json
sys.stdout.reconfigure(encoding="utf-8")
d=pymupdf.open(r'D:\Antigravity-workspace\Earnings\cache\raw_docs\roblox\presentation\2026Q3_presentation_Roblox_Q3_2026_Investor_Data_Sheet.pdf')
for pn in range(5):
  ws=d[pn].get_text('words')
  rows={}
  for w in ws: rows.setdefault(round(w[3]/2.5),[]).append(w)
  print('=== PAGE',pn+1)
  for k in sorted(rows):
    r=sorted(rows[k],key=lambda w:w[0])
    lab=' '.join(w[4] for w in r if w[0]<250)
    vals=[(w[4],int((w[0]+w[2])/2)) for w in r if w[0]>=250]
    print(lab,'|',' '.join(f'{v}@{x}' for v,x in vals))
