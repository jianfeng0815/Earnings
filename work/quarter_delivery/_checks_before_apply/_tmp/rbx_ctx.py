import json,sys,re,pathlib
sys.stdout.reconfigure(encoding="utf-8")
R=pathlib.Path("D:/Claude-Workspace/Earnings")
d=json.load(open(R/"work/extract/roblox/info.json",encoding="utf-8"))["items"]
ids=[int(x) for x in sys.argv[1].split(",")]
before=int(sys.argv[2]) if len(sys.argv)>2 else 1500
after=int(sys.argv[3]) if len(sys.argv)>3 else 800
def norm(s): return re.sub(r"\s+"," ",s.replace("\u200b",""))
for i in ids:
    x=d[i]
    print(f"\n######## #{i} {x['q']} {x['type']} spk={x.get('speaker')} date={x.get('date')}\nT: {x['text']}")
    if not x.get("file"): print("B:",x.get("basis")); continue
    t=(R/"work/text/roblox"/x["file"]).read_text(encoding="utf-8")
    nt=norm(t); q=norm(x["quote"])
    p=nt.find(q[:60])
    if p<0: print("QUOTE NOT FOUND"); continue
    # find speaker: look for patterns of title lines
    pre=nt[max(0,p-before):p]
    print("CTX>>",pre,"[[[",nt[p:p+len(q)],"]]]",nt[p+len(q):p+len(q)+after])
