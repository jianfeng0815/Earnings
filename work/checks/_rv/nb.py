import json,sys,re
sys.stdout.reconfigure(encoding="utf-8")
s=sys.argv[1]; extra=sys.argv[2:] 
it=json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
prof=open(f"registry/profiles/{s}.md",encoding="utf-8").read()
names=set(extra)
sec=prof.split("官方中文名")[1].split("\n## ")[0] if "官方中文名" in prof else ""
for line in sec.splitlines():
    if not line.startswith("|") or "---" in line: continue
    c=[x.strip() for x in line.strip("|").split("|")]
    if len(c)<2: continue
    for cell in c[:2]:
        for n in re.split(r"[／/、]| / ",re.sub(r"（.*?）|\(.*?\)","",cell)):
            n=n.strip()
            if len(n)>=2 and not n.startswith("http") and n not in ("原名","—","-"): names.add(n)
names=sorted(names,key=len,reverse=True)
for i,x in enumerate(it):
    t=x["text"]; plain=re.sub(r"《[^》]*》","",t)
    hits=[n for n in names if n in plain]
    # remove hits that are substrings of longer hits
    hits=[h for h in hits if not any(h!=o and h in o for o in hits)]
    if hits: print(f"#{i} {x['q']} {hits} :: {t}")
    for b in re.findall(r"《([^》]*)》",t):
        if b not in prof: print(f"   NOT-IN-PROFILE #{i} 《{b}》")
