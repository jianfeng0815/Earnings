import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
for i,it in enumerate(d['items']):
  print('#%d'%i, it.get('q'), it.get('type'), '|', it.get('product'), '|', it.get('speaker'), '|', it.get('date'))
  print('  T:', it.get('text'))
  if it.get('basis'): print('  B:', it.get('basis'))
  print('  F:', it.get('file'), 'p', it.get('page'))
  print('  Q:', it.get('quote'))
  extra={k:v for k,v in it.items() if k not in ('q','type','product','speaker','date','text','basis','file','page','quote')}
  if extra: print('  X:', extra)
