import re,sys,glob,pathlib
sys.stdout.reconfigure(encoding="utf-8")
T=pathlib.Path("work/text/taketwo")
labs=sys.argv[2:]
for f in sorted(T.glob(sys.argv[1])):
    t=f.read_text(encoding="utf-8")
    parts=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
    print("##",f.name)
    for i in range(1,len(parts)-1,2):
        p=int(parts[i])
        for ln in parts[i+1].split("\n"):
            for l in labs:
                if re.match(l,ln):
                    print(p,"|",ln[:150])
