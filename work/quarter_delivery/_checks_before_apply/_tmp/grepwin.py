import re,sys
sys.stdout.reconfigure(encoding='utf-8')
t=open(sys.argv[1],encoding='utf-8').read()
pat=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 400
idx=[m.start() for m in re.finditer(pat,t)]
wins=[]
for i in idx:
    if wins and i-wins[-1][1]<w: wins[-1][1]=i+w
    else: wins.append([max(0,i-w),i+w])
for a,b in wins: print('----',a); print(t[a:b])
