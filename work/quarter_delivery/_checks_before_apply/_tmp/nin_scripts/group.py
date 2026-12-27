import fitz,glob,os,subprocess
D='work/checks/_tmp/nintendo_png/'
pages=[l.split() for l in open('work/checks/_tmp/nin_scripts/pages.txt') if l.strip()]
done={('2024Q1_earnings_Nintendo_Fiscal_Year',p) for p in ('2','7','13')}|{('2024Q1_earnings_Nintendo_Financial_Results',p) for p in ('10','19','20')}|{('2024Q2_earnings_Nintendo_1Q_Three_Months',p) for p in ('1','2','5')}
crops=[]
for fn,p in pages:
    if (fn,p) in done: continue
    for x in glob.glob(D+'a_*'): os.remove(x)
    subprocess.run(['python','-I','work/checks/_tmp/nin_scripts/annot.py',fn,p],capture_output=True)
    fs=sorted(glob.glob(D+f'a_{p}_*.jpg'),key=lambda s:int(s.rsplit('_',1)[1][:-4]))
    for f in fs:
        pm=fitz.Pixmap(f); crops.append((fn[:6]+fn[-14:]+':'+p,pm))
groups=[];cur=[];h=0
for t,pm in crops:
    if h+pm.height>1150 and cur: groups.append(cur);cur=[];h=0
    cur.append((t,pm)); h+=pm.height+6
groups.append(cur)
for x in glob.glob(D+'G*.jpg'): os.remove(x)
for gi,g in enumerate(groups):
    W=max(p.width for _,p in g); H=sum(p.height+6 for _,p in g)
    dst=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,W,H),False); dst.clear_with(255); y=0
    for _,p in g:
        p=fitz.Pixmap(fitz.csRGB,p) if p.n!=3 else p
        p.set_origin(0,y); dst.copy(p,p.irect); y+=p.height+6
    for q in (55,45,35,28):
        dst.save(D+f'G{gi:02d}.jpg',jpg_quality=q)
        if os.path.getsize(D+f'G{gi:02d}.jpg')<75000: break
    print(f'G{gi:02d}',H,os.path.getsize(D+f'G{gi:02d}.jpg'),sorted(set(t for t,_ in g),key=lambda s:[t for t,_ in g].index(s)))
