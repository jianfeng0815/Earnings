import json,re,glob,sys
sys.stdout.reconfigure(encoding="utf-8")
names=[("GTA VI","Grand Theft Auto VI"),("Grand Theft Auto VI","Grand Theft Auto VI"),("Grand Theft Auto V","Grand Theft Auto V"),
("Red Dead Redemption 2","Red Dead Redemption 2"),("Red Dead Redemption","Red Dead Redemption"),("RDR","Red Dead Redemption"),
("GTA Online","GTA Online"),("NBA 2K24 MyTeam","NBA 2K24 MyTeam"),("NBA 2K24","NBA 2K24"),("NBA 2K25","NBA 2K25"),("NBA 2K26","NBA 2K26"),("NBA 2K27","NBA 2K27"),("NBA 2K","NBA 2K"),
("Match Factory!","Match Factory!"),("Toon Blast","Toon Blast"),("Toy Blast","Toy Blast"),("Empires & Puzzles","Empires & Puzzles"),
("Star Wars: Hunters","Star Wars: Hunters"),("Game of Thrones: Legends","Game of Thrones: Legends"),("PGA TOUR 2K25","PGA TOUR 2K25"),("WWE 2K25","WWE 2K25"),("WWE 2K26","WWE 2K26"),
("Color Block Jam","Color Block Jam"),("Top Eleven","Top Eleven"),("Words With Friends","Words With Friends"),("CSR","CSR"),("GTA","GTA")]
names.sort(key=lambda x:-len(x[0]))
alt="|".join(re.escape(a) for a,_ in names); mp=dict(names)
pat=re.compile(r"(?<![《A-Za-z0-9])("+alt+r")(?![A-Za-z0-9+》])")
def f(m): return "《"+mp[m.group(1)]+"》"
for p in sorted(glob.glob("work/extract/taketwo/parts/info_*.json")):
    d=json.load(open(p,encoding="utf-8")); ch=False
    for x in d:
        t=pat.sub(f,x["text"])
        t=t.replace("《Red Dead Redemption》系列","《Red Dead Redemption》系列")
        if t!=x["text"]: print(x["q"],x["text"],"\n   ->",t); x["text"]=t; ch=True
    if ch: json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
