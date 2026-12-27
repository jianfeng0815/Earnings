import fitz,sys
# args: file page y0 y1 x0 x1 width_px tag
fn,p=sys.argv[1],int(sys.argv[2]); y0,y1,x0,x1=map(float,sys.argv[3:7]); wpx=int(sys.argv[7]); tag=sys.argv[8]
R='D:/Antigravity-workspace/Earnings/cache/raw_docs/nintendo/'
sub='presentation' if '_presentation_' in fn else 'earnings'
pg=fitz.open(R+sub+'/'+fn+'.pdf')[p-1]; r=pg.rect
clip=fitz.Rect(r.x0+x0*r.width,r.y0+y0*r.height,r.x0+x1*r.width,r.y0+y1*r.height)
dpi=int(wpx/(clip.width/72))
pm=pg.get_pixmap(dpi=dpi,clip=clip,colorspace=fitz.csGRAY)
out=f'D:/Claude-Workspace/Earnings/work/checks/_tmp/nintendo_png/k_{tag}.jpg'; pm.save(out,jpg_quality=55); print(out,pm.width,pm.height)
