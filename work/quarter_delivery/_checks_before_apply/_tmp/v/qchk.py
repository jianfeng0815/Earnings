import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug=sys.argv[1]
root=pathlib.Path('work/text')/slug
texts={f.name:re.sub(r'\s+',' ',f.read_text(encoding='utf-8')) for f in root.glob('*.txt')}
norm=lambda s:re.sub(r'\s+',' ',s).strip()
d=json.load(open(f'work/extract/{slug}/info.json',encoding='utf-8'))
for i,it in enumerate(d['items']):
  if it.get('quote'):
    f=it['file']
    ok = f in texts and norm(it['quote']) in texts[f]
    print(i,'QUOTE',ok, f[:6]==it['q'], len(it['text']))
  if it.get('basis'):
    segs=re.findall(r"[A-Za-z][A-Za-z0-9 ,.$%'\-()]{25,}",it['basis'])
    for s in segs:
      s=s.strip(' .,')
      parts=[p.strip() for p in s.split('...')]
      hits=[fn for fn,t in texts.items() if all(p in t for p in parts if len(p)>5)]
      print(i,'BASIS',bool(hits),[h[:6] for h in hits][:4],'|',s[:90])
