import json,fitz,sys,os
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
D='D:/Claude-Workspace/Earnings/work/checks/_tmp/nintendo_png/'
key=sys.argv[1]; P=int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 800
hy0=float(sys.argv[4]) if len(sys.argv)>4 else None  # optional extra top (header) y in pt
idx=[i for i,x in enumerate(f) if x['file'][:-4]==key and x['page']==P]
fn=key; sub='presentation' if '_presentation_' in fn else 'earnings'
doc=fitz.open(R+sub+'/'+fn+'.pdf'); pg=doc[P-1]; r=pg.rect
Wd=pg.get_text('words'); boxes={}
for i in idx:
    x=f[i]; raw=x['raw']
    for w in Wd:
        if w[4] in (raw,raw.lstrip('-'),'('+raw.lstrip('-')+')','△'+raw.lstrip('-'),'▲'+raw.lstrip('-')):
            boxes.setdefault(tuple(w[:4]),[]).append(i)
ys=[b[1] for b in boxes]+[b[3] for b in boxes]
for b,ii in boxes.items():
    rr=fitz.Rect(b)+(-1,-1,1,1); pg.draw_rect(rr,color=(1,0,0),width=0.8)
    pg.insert_text((b[2]+1,b[1]+3),','.join(map(str,ii)),fontsize=6,color=(0,0,1))
xs=[b[0] for b in boxes]+[b[2] for b in boxes]
x0=max(0,min(min(xs)-260,40)); x1=r.width
sc=W/(x1-x0)
yl=sorted(set([b[1] for b in boxes]))
cl=[[yl[0],yl[0]]]
for y in yl[1:]:
    if y-cl[-1][1]>45: cl.append([y,y])
    else: cl[-1][1]=y
outs=[]
for k,(a,c) in enumerate(cl):
    a=a-(75 if k==0 else 48) if hy0 is None or k>0 else hy0; c=c+16
    while c-a>0:
        cc=min(c,a+400/sc)
        pm=pg.get_pixmap(matrix=fitz.Matrix(sc,sc),clip=fitz.Rect(x0,max(0,a),x1,cc))
        o=D+f'a_{P}_{len(outs)}.jpg'; pm.save(o,jpg_quality=60); outs.append((o[-12:],pm.width,pm.height)); a=cc-3
        if cc>=c: break
print(len(idx),'facts',len(boxes),'boxes',outs)
