import json,fitz,os,glob
f=json.load(open('work/extract/nintendo/facts.json',encoding='utf-8'))['facts']
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
D='work/checks/_tmp/nintendo_png/'
for x in glob.glob(D+'g_*'): os.remove(x)
g=sorted(set((x['file'],x['page']) for x in f))
for fn,p in g:
    b=fn[:-4]; sub='presentation' if '_presentation_' in fn else 'earnings'
    pg=fitz.open(R+sub+'/'+b+'.pdf')[p-1]; r=pg.rect
    dpi=int(870/(r.width/72))
    hpx=r.height/72*dpi; n=max(1,int(-(-hpx//560)))
    for k in range(n):
        a=max(0,k/n-0.02); c=min(1,(k+1)/n+0.02)
        clip=fitz.Rect(r.x0,r.y0+a*r.height,r.x1,r.y0+c*r.height)
        pg.get_pixmap(dpi=dpi,clip=clip,colorspace=fitz.csGRAY).save(D+f'g_{b}_p{p}_{k}.jpg',jpg_quality=60)
