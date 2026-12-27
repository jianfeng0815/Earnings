import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('work/text/tencent')
d=json.load(open('work/extract/tencent/info.json',encoding='utf-8'))['items']
pat=re.compile(r'(Martin Lau|James Mitchell|John Lo\w*|Pony Ma|Wendy Huang|spk\d+|[A-Z][a-z]+ [A-Z][a-z]+\s+(?:Analyst|President|Chief|Director|Chairman|Operator|Investor))')
for i,x in enumerate(d):
  if 'quote' not in x or 'transcript' not in x['file']: continue
  t=re.sub(r'\s+',' ',(R/x['file']).read_text(encoding='utf-8')); q=re.sub(r'\s+',' ',x['quote'])
  k=t.find(q[:50])
  labs=[m for m in pat.finditer(t[:k])]
  print('#%d'%i,x['speaker'],'->',[m.group(0) for m in labs[-3:]], 'pos',k)
