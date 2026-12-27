import json,collections,sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
d=json.load(open('work/extract/krafton/facts.json',encoding='utf-8'))
f=d['facts']
groups=collections.defaultdict(list)
for i,x in enumerate(f): groups[(x['file'],x['page'])].append(i)
keys=sorted(groups)
args=sys.argv[1:]
show_page = args and args[0]!='nopage'
if args and args[0]=='nopage': args=args[1:]
for g in args:
    k=keys[int(g)]
    print('#####',g,k)
    if show_page:
        t=pathlib.Path('work/text/krafton',k[0]).read_text(encoding='utf-8')
        if k[1]==0: print('(transcript)')
        else:
            parts=re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
            dd={int(parts[i]):parts[i+1] for i in range(1,len(parts)-1,2)}
            print(dd.get(k[1]))
    for i in groups[k]:
        x=f[i]
        print(f"#{i} {x['m']} {x['q']} {x['kind']} raw={x['raw']} f={x['factor']} v={x['value']} R={x.get('restated_in','')} | {x['quote']}")
