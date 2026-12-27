import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug=sys.argv[1]
R=pathlib.Path('work/text/'+slug)
d=json.load(open(f'work/extract/{slug}/info.json',encoding='utf-8'))['items']
ids=[int(x) for x in sys.argv[2].split(',')]; B=int(sys.argv[3]); A=int(sys.argv[4])
for i in ids:
  x=d[i]
  if not x.get('quote'): continue
  t=(R/x['file']).read_text(encoding='utf-8')
  tn=re.sub(r'\s+',' ',t); q=re.sub(r'\s+',' ',x['quote'])
  k=tn.find(q[:50])
  print('='*10,'#%d'%i,x['text'],'| spk',x.get('speaker'))
  print(tn[max(0,k-B):k+len(q)+A] if k>=0 else 'NOT FOUND')
