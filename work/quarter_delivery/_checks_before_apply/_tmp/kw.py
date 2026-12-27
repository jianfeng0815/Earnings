import re,sys
sys.stdout.reconfigure(encoding='utf-8')
t=open(sys.argv[1],encoding='utf-8').read()
pat=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 400
last=-10**9
for m in re.finditer(pat,t,re.I):
    if m.start()<last: continue
    s=max(0,m.start()-w); e=min(len(t),m.end()+w)
    print('@',m.start(),'::',t[s:e].replace('\n',' '));print('---')
    last=e
