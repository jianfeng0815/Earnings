# usage: comp.py OUT file:page [file:page ...]  -> stitch annotated crops vertically
import sys,subprocess,glob,os,fitz
D='D:/Claude-Workspace/Earnings/work/checks/_tmp/nintendo_png/'
out=sys.argv[1]; pms=[]
for fp in sys.argv[2:]:
    fn,p=fp.rsplit(':',1)
    for x in glob.glob(D+'a_*'): os.remove(x)
    subprocess.run(['python','-I','work/checks/_tmp/nin_scripts/annot.py',fn,p],capture_output=True)
    fs=sorted(glob.glob(D+f'a_{p}_*.jpg'),key=lambda s:int(s.rsplit('_',1)[1][:-4]))
    for f in fs: pms.append(fitz.Pixmap(f))
W=max(p.width for p in pms); H=sum(p.height+4 for p in pms)
dst=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,W,H),False); dst.clear_with(255)
y=0
for p in pms:
    p=fitz.Pixmap(fitz.csRGB,p) if p.n!=3 else p
    p.set_origin(0,y); dst.copy(p,p.irect); y+=p.height+4
for q in (60,50,40,32,25):
    dst.save(D+out+'.jpg',jpg_quality=q)
    if os.path.getsize(D+out+'.jpg')<36000: break
print(out,W,H,q,os.path.getsize(D+out+'.jpg'))
