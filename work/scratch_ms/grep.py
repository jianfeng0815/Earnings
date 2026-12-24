import sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
T=pathlib.Path("work/text/microsoft")
sub=sys.argv[1]; pat=re.compile(sys.argv[2])
for f in sorted(T.glob("*.txt")):
    if sub not in f.name: continue
    pg=0
    for ln in f.read_text(encoding="utf-8").split("\n"):
        m=re.match(r"=== PAGE (\d+)",ln)
        if m: pg=int(m.group(1)); continue
        if pat.search(ln): print(f"{f.name[:30]}|p{pg}|{ln[:300]}")
