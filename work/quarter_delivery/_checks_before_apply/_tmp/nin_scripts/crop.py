import fitz,sys
fn,p=sys.argv[1],int(sys.argv[2]); y0,y1=float(sys.argv[3]),float(sys.argv[4])
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
sub='presentation' if '_presentation_' in fn else 'earnings'
pg=fitz.open(R+sub+'/'+fn+'.pdf')[p-1]; r=pg.rect
dpi=int(870/(r.width/72))
clip=fitz.Rect(r.x0,r.y0+y0*r.height,r.x1,r.y0+y1*r.height)
out=f'D:/Claude-Workspace/Earnings/work/checks/_tmp/nintendo_png/c_p{p}_{int(y0*100)}.jpg'
pg.get_pixmap(dpi=dpi,clip=clip,colorspace=fitz.csGRAY).save(out,jpg_quality=55); print(out)
