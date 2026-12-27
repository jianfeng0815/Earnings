import json,fitz,sys,collections
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
key=sys.argv[1]; P=int(sys.argv[2])
docs={}
for i,x in enumerate(f):
    if not (x['file'].startswith(key) and x['page']==P): continue
    fn=x['file'][:-4]; sub='presentation' if '_presentation_' in fn else 'earnings'
    pg=fitz.open(R+sub+'/'+fn+'.pdf')[P-1]
    W=pg.get_text('words')
    hits=[w for w in W if w[4]==x['raw'] or w[4]==x['raw'].lstrip('-') or w[4]=='('+x['raw'].lstrip('-')+')']
    desc=[]
    for h in hits:
        yc=(h[1]+h[3])/2
        row=' '.join(w[4] for w in W if abs((w[1]+w[3])/2-yc)<2.5 and w[2]<h[0] and not any(c.isdigit() for c in w[4]))[-45:]
        desc.append(f"x{h[0]:.0f}y{h[1]:.0f}[{row}]")
    print(i,x['m'],x['q'],x['kind'],x['raw'],x['factor'],'|',' ; '.join(desc) or 'NOHIT', '| restated' if x.get('restated_in') else '')
