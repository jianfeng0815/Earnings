import re,sys
sys_=__import__("sys"); sys_.stdout.reconfigure(encoding="utf-8")
p=sys.argv[1]; pat=sys.argv[2]; w=int(sys.argv[3])
t=open(p,encoding='utf-8').read()
spans=[]
for m in re.finditer(pat,t):
    a,b=max(0,m.start()-w),min(len(t),m.end()+w)
    if spans and a<=spans[-1][1]: spans[-1][1]=max(spans[-1][1],b)
    else: spans.append([a,b])
for a,b in spans: print('--['+str(a)+']', t[a:b].replace('\n',' ')); print()
