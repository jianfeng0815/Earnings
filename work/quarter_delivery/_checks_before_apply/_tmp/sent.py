import re,sys
sys_=__import__("sys"); sys_.stdout.reconfigure(encoding="utf-8")
p,pat=sys.argv[1],sys.argv[2]
t=open(p,encoding='utf-8',errors='ignore').read()
t=re.sub(r'\s+',' ',t)
ss=re.split(r'(?<=[.?!])\s+',t)
seen=set()
for i,s in enumerate(ss):
    if re.search(pat,s,re.I) and len(s)<1500 and s not in seen:
        seen.add(s); print(i,'|',s)
