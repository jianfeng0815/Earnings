import json,re,glob,sys,pathlib
sys.stdout.reconfigure(encoding="utf-8")
R=pathlib.Path("D:/Claude-Workspace/Earnings")
def norm(s):
    s=s.replace("\u2212","-").replace("（","(").replace("）",")").replace("，",",")
    return re.sub(r"\s+","",s)
cache={}
def pages(f):
    if f not in cache:
        t=(R/"work/text/37"/f).read_text(encoding="utf-8")
        p=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
        cache[f]={int(p[i]):p[i+1] for i in range(1,len(p)-1,2)}
    return cache[f]
changed=[]
for fp in sorted(glob.glob(str(R/"work/extract/37/parts/info_*.json"))):
    items=json.load(open(fp,encoding="utf-8")); out=[]
    for it in items:
        t=it["text"]
        if t.startswith("重点储备：日式Q版MMO《代号MLK》"):
            it["text"]="年报储备表较半年报新列入西方魔幻MMO《失落之门：序章》、生存SLG《代号XSSLG》、东方玄幻SLG《代号GMSLG》"
            it["quote"]="自研 失落之门：序章 西方魔幻MMORPG 全球 自研 代号MLK 日式Q 版MMORPG 全球 自研 代号正奇SLG 写实三国SLG 全球 自研 代号M1 欧美卡通休闲 全球 自研 代号MR Q 版RPG 全球 自研 代号DLXD Q 版玄幻RPG 全球 自研 代号XSSLG 美式卡通生存SLG 全球 自研 代号GMSLG 东方玄幻SLG 全球"
            it["page"]=16; changed.append(("rewrite13",it["text"]))
        if t.startswith("全年收入增量来自《寻道大千》"):
            it["text"]="H1口径收入增量来自《寻道大千》《霸业》《灵魂序章》等并随之加大买量；1-9月运营超3年老游戏流水回落，全年利润基本持平"
            it["basis"]="2024H1报告p17（H1口径）：营业收入增长主要系《寻道大千》《霸业》《灵魂序章》等表现良好，销售费用增长主要系增大《寻道大千》《霸业》《无名之辈》《灵魂序章》等流量投放；2024Q3季报p2（1-9月口径）：《叫我大掌柜》《云上城之歌》等运营超3年产品流水自然回落；年报p13：全年营收+5.40%、归母净利+0.54%；年报p24：销售费用+6.84%（未给原因），p165互联网流量费91.51亿 vs 84.66亿"
            changed.append(("rewrite15",it["text"]))
        if t.startswith("2025年度拟每10股派4.0元"):
            it["text"]="2026年中期分红规划：每期上限由此前的5亿元改为不超过当期归母净利润（Q1、H1、Q3结合业绩分红）"
            it["quote"]="公司2026 年中期分红规划：拟2026 年第一季度、半年度、第三季度结合未分配利润与当期业绩进行分红，分别以当时的分红派息股权登记日实际发行在外的总股本剔除上市公司回购专用证券账户的股份为基数，每期派发现金红利总金额不超过当期实现的归属于上市公司股东的净利润"
            changed.append(("rewrite32",it["text"]))
        q=it.get("quote"); pg=it.get("page")
        if q and pg:
            P=pages(it["file"]); nq=norm(q)
            if nq not in norm(P.get(pg,"")) and nq in norm(P.get(pg+1,"")):
                changed.append(("page",it["q"],t[:20],pg,pg+1)); it["page"]=pg+1
        out.append(it)
    open(fp,"w",encoding="utf-8").write(json.dumps(out,ensure_ascii=False,indent=1)+"\n")
for c in changed: print(c)
print(len([c for c in changed if c[0]=="page"]))
