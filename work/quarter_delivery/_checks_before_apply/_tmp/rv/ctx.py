import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug=sys.argv[1]
R=pathlib.Path('work/text/'+slug)
d=json.load(open(f'work/extract/{slug}/info.json',encoding='utf-8'))['items']
ids=[int(x) for x in sys.argv[2].split(',')]; B=int(sys.argv[3]); A=int(sys.argv[4])
for i in ids:
  x=d[i]
  print('='*10,'#%d'%i,x['q'],x.get('speaker',''),'|',x['text'])
  if x.get('basis'): print('BASIS:',x['basis'])
  if 'quote' not in x or not x.get('file'): print('QUOTE:',x.get('quote')); continue
  t=(R/x['file']).read_text(encoding='utf-8')
  tn=re.sub(r'\s+',' ',t); q=re.sub(r'\s+',' ',x['quote'])
  k=tn.find(q[:60])
  print('QUOTE:',x['quote'])
  print('CTX:',tn[max(0,k-B):k] , ' <<Q>> ', tn[k+len(q):k+len(q)+A] if k>=0 else 'NOT FOUND')
