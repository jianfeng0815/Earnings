import sys,glob,re,zipfile
from PIL import Image, ImageDraw
d=sys.argv[1]; fs=sorted(glob.glob(d+'/s*_0.png'))
W,H=400,225; cols=4; rows=(len(fs)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,H*rows),'white'); dr=ImageDraw.Draw(sheet)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((W,H)); x,y=(i%cols)*W,(i//cols)*H; sheet.paste(im,(x,y)); dr.text((x+5,y+5),f.split('/')[-1].split('\\')[-1],fill='red')
sheet.save(d+'/sheet.jpg',quality=60); print(len(fs))
