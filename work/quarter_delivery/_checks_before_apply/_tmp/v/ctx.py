import sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug,fsub,pat=sys.argv[1],sys.argv[2],sys.argv[3]
b=int(sys.argv[4]) if len(sys.argv)>4 else 600
a=int(sys.argv[5]) if len(sys.argv)>5 else 300
for f in sorted(pathlib.Path('work/text',slug).glob('*.txt')):
  if fsub not in f.name: continue
  t=re.sub(r'[ \t]+',' ',f.read_text(encoding='utf-8'))
  for m in re.finditer(pat,t,re.I):
    print('=====',f.name,m.start()); print(t[max(0,m.start()-b):m.end()+a].replace('\n',' ¶ '))
