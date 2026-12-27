import json,collections,sys,re
sys.stdout.reconfigure(encoding="utf-8")
d=json.load(open('work/extract/krafton/facts.json',encoding='utf-8'))
f=d['facts']
def qi(q): return int(q[:4])*4+int(q[5])-1
def qs(i): return f"{i//4}Q{i%4+1}"
num=re.compile(r"\(?-?[\d,]+\.?\d*\)?%?")
for i,x in enumerate(f):
    R=x['file'][:6]; rq=qi(R)
    toks=[t for t in num.findall(x['quote'])]
    # find raw positions
    pos=[k for k,t in enumerate(toks) if t==x['raw']]
    d_=rq-qi(x['q'])
    rs=x.get('restated_in')
    flag=[]
    if rs and rs!=R: flag.append('restated_in!=fileQ')
    if d_>0 and qi(x['q'])>=qi('2024Q1') and not rs: flag.append('older q no restated_in')
    if d_==0 and rs: flag.append('same q but restated')
    if d_<0: flag.append('future q')
    print(f"#{i} {R} {x['m']} q={x['q']} lag={d_} {x['kind']} R={rs or ''} pos={pos}/{len(toks)} {' '.join(flag)}")
