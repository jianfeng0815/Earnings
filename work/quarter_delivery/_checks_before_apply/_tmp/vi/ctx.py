import json,sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 500
sel=set(int(x) for x in sys.argv[3].split(',')) if len(sys.argv)>3 else None
items=json.load(open(f'work/extract/{s}/info.json',encoding='utf-8'))['items']
ex=json.load(open('registry/intake_exclusions.json',encoding='utf-8')).get(s,{})
def norm(t): return re.sub(r'\s+',' ',t)
cache={}
def page(fn,pg):
    if fn not in cache:
        t=pathlib.Path('work/text',s,fn).read_text(encoding='utf-8')
        p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        d={int(p[i]):p[i+1] for i in range(1,len(p)-1,2)}
        d[0]=t
        cache[fn]=d
    return cache[fn].get(pg,'')
for i,x in enumerate(items):
    if sel and i not in sel: continue
    if x['type']=='分析': continue
    fn=x.get('file'); 
    flag=' EXCLUDED:'+ex[fn] if fn in ex else ''
    if not x['file'].startswith(x['q']): flag+=' QMISMATCH'
    pg=norm(page(fn,x['page'])); q=norm(x['quote'])
    pos=pg.find(q)
    if pos<0:
        for k in (60,30,15):
            pos=pg.find(q[:k])
            if pos>=0: break
    print(f'===#{i} {x["q"]} {x["type"]} {fn} p{x["page"]}{flag} found={pos>=0} len={len(x["text"])}')
    print('T:',x['text'])
    if pos>=0:
        print('C:',pg[max(0,pos-W):pos+len(q)+W])
