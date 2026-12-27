import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug=sys.argv[1]; names=sys.argv[2].split('|')
d=json.load(open(f'work/extract/{slug}/info.json',encoding='utf-8'))
for i,it in enumerate(d['items']):
  if not it.get('quote') or 'transcript' not in it['file'].lower(): continue
  t=re.sub(r'\s+',' ',pathlib.Path('work/text',slug,it['file']).read_text(encoding='utf-8'))
  q=re.sub(r'\s+',' ',it['quote']).strip(); p=t.find(q)
  best=(-1,None)
  for n in names:
    k=t.rfind(n,0,p)
    if k>best[0]: best=(k,n)
  print(i,it['speaker'],'<=>',best[1], t[best[0]:best[0]+60] if best[0]>=0 else '')
