import sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
fn,pg=sys.argv[1],int(sys.argv[2])
fs=[f for f in pathlib.Path('work/text/krafton').glob('*.txt') if fn in f.name]
t=fs[0].read_text(encoding='utf-8')
parts=re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
d={int(parts[i]):parts[i+1] for i in range(1,len(parts)-1,2)}
s='|'.join(x.strip() for x in d[pg].split('\n') if x.strip())
m=re.search(r"\(?(Unit: )?KRW bn\)?\|[1-4]Q 20\d\d",s)
i=m.start() if m else 0
print(fs[0].name,pg, s[i:i+900]); print()
