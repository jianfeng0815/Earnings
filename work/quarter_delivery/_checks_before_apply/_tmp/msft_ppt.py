import zipfile,re,sys,os
p,out=sys.argv[1],sys.argv[2]
z=zipfile.ZipFile(p)
os.makedirs(out,exist_ok=True)
slides=sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$',n)],key=lambda n:int(re.findall(r'\d+',n)[0]))
for s in slides:
    num=re.findall(r'\d+',s)[0]
    rel=z.read(f'ppt/slides/_rels/slide{num}.xml.rels').decode()
    imgs=re.findall(r'Target="\.\./media/([^"]+)"',rel)
    for i,im in enumerate(imgs):
        ext=im.split('.')[-1]
        open(f'{out}/s{int(num):02d}_{i}.{ext}','wb').write(z.read('ppt/media/'+im))
    print(num,imgs)
