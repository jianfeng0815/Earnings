import sys,glob
from PIL import Image
d=sys.argv[1]; fs=sorted(glob.glob(d+'/s*.png'))
W,H=480,270; cols=4; rows=(len(fs)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,H*rows),'white')
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((W,H)); sheet.paste(im,((i%cols)*W,(i//cols)*H))
sheet.save(d+'/sheet.png'); print(len(fs))
