import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
slug=sys.argv[1]
R=pathlib.Path('work/text/'+slug)
d=json.load(open(f'work/extract/{slug}/info.json',encoding='utf-8'))['items']
n=lambda s:re.sub(r'\s+','',s)
for i,x in enumerate(d):
  L=len(x['text'])
  if not x.get('quote'):
    print(i,'len',L,'(analysis)'); continue
  t=(R/x['file']).read_text(encoding='utf-8')
  parts=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
  segs=[(0,parts[0])]+[(int(parts[j]),parts[j+1]) for j in range(1,len(parts)-1,2)]
  q=n(x['quote'])
  full=[p for p,b in segs if q in n(b)]
  head=[p for p,b in segs if q[:25] in n(b)]
  flag='' if (x['page'] in full or (x['page']==0)) else ' <<< PAGE MISMATCH'
  print(i,'len',L,'page',x['page'],'full',full[:3],'head',head[:3],flag)
