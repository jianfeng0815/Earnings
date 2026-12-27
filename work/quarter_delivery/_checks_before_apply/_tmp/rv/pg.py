import json,sys,re,pathlib
sys.stdout.reconfigure(encoding='utf-8')
s=sys.argv[1]; d=json.load(open(f'work/extract/{s}/info.json',encoding='utf-8'))['items']
norm=lambda x: re.sub(r'\s+','',x)
for i,x in enumerate(d):
    if 'quote' not in x: continue
    t=pathlib.Path(f'work/text/{s}/{x["file"]}').read_text(encoding='utf-8')
    if x['page']==0: pages={0:t}
    else:
        parts=re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M); pages={int(parts[k]):parts[k+1] for k in range(1,len(parts)-1,2)}
    q=norm(x['quote']); ok=q in norm(pages.get(x['page'],''))
    if not ok:
        where=[p for p,v in pages.items() if q in norm(v)]
        print(i,x['page'],'NOT on page; found on',where)
print('done',len(d))
