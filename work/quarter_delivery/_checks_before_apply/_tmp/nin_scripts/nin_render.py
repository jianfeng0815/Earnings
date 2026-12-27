import json,fitz,os,collections
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
g=collections.defaultdict(list)
for i,x in enumerate(f): g[(x['file'],x['page'])].append(i)
for (fn,p) in sorted(g):
    base=fn[:-4]+'.pdf'; sub='presentation' if '_presentation_' in fn else 'earnings'
    d=fitz.open(R+sub+'/'+base)
    out=f'work/checks/_tmp/nintendo_png/{fn[:-4]}_p{p}.png'
    if not os.path.exists(out): d[p-1].get_pixmap(dpi=110).save(out)
print('ok',len(g))
