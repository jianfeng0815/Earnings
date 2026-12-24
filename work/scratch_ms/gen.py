import re, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
T = pathlib.Path("work/text/microsoft")
cache = {}
def load(f):
    if f not in cache:
        pg = 0; out = []
        for ln in (T/f).read_text(encoding="utf-8").split("\n"):
            m = re.match(r"=== PAGE (\d+)", ln)
            if m: pg = int(m.group(1)); continue
            out.append((pg, ln.strip()))
        cache[f] = out
    return cache[f]
def fname(q, typ): return {"10Q":f"{q}_earnings_Microsoft_10Q.txt","10K":f"{q}_earnings_Microsoft_10K.txt","ER":f"{q}_earnings_Microsoft_Earnings_Release.txt","8K":"2026Q3_earnings_Microsoft_FY27Q1_Press_Release_8K_EX99-1.txt"}[typ]
facts = []; errs = []
def tok(raw): return re.compile(r"(?<![\d,.])" + re.escape(raw) + r"(?![\d,]|\.\d)")
def F(m, q, kind, src, pat, raw, restated=None, factor=1, phrase=None, srcq=None):
    # srcq: quarter of source file (defaults to restated or q)
    sq = srcq or restated or q
    f = fname(sq, src)
    for pg, ln in load(f):
        if phrase:
            if phrase in ln: quote = phrase; break
        elif re.search(pat, ln) and tok(raw).search(ln):
            quote = ln; break
    else:
        errs.append((m, q, kind, f, pat, raw)); return
    d = {"m": m, "q": q, "kind": kind, "raw": raw, "factor": factor, "value": round(float(raw.replace(",","").replace("%","").strip("()")) * (-1 if raw.startswith("(") and raw.endswith(")") else 1) * factor, 9),
         "file": f, "page": pg, "quote": quote}
    if restated: d["restated_in"] = restated
    facts.append(d)

REV = r"^Total revenue \|"; OI = r"^Operating income \|"; NI = r"^Net income \|"
# (q, src, rev, oi, ni)
own = {
 "2023Q1": ("10Q","2024Q1","52,857","22,352","18,299"),
 "2023Q2": ("ER","2024Q2","56,189","24,254","20,081"),
 "2023Q3": ("10Q","2024Q3","56,517","26,895","22,291"),
 "2023Q4": ("10Q","2024Q4","62,020","27,032","21,870"),
 "2024Q1": ("10Q","2024Q1","61,858","27,581","21,939"),
 "2024Q2": ("ER","2024Q2","64,727","27,925","22,036"),
 "2024Q3": ("10Q","2024Q3","65,585","30,552","24,667"),
 "2024Q4": ("10Q","2024Q4","69,632","31,653","24,108"),
 "2025Q1": ("10Q","2025Q1","70,066","32,000","25,824"),
 "2025Q2": ("ER","2025Q2","76,441","34,323","27,233"),
 "2025Q3": ("10Q","2025Q3","77,673","37,961","27,747"),
 "2025Q4": ("10Q","2025Q4","81,273","38,275","38,458"),
 "2026Q1": ("10Q","2026Q1","82,886","38,398","31,778"),
 "2026Q2": ("ER","2026Q2","90,007","40,603","35,766"),
 "2026Q3": ("8K","2026Q3","92,279","45,915","36,629"),
}
for q,(src,sq,r,o,n) in own.items():
    for m,p,v in (("grp_rev",REV,r),("grp_oi",OI,o),("grp_ni",NI,n)):
        F(m,q,"Q",src,p,v,srcq=sq)
# restated/comparison (q, restated_in, src) same values
cmp_ = {"2024Q1":("2025Q1","10Q"),"2024Q2":("2025Q2","ER"),"2024Q3":("2025Q3","10Q"),"2024Q4":("2025Q4","10Q"),
        "2025Q1":("2026Q1","10Q"),"2025Q2":("2026Q2","ER"),"2025Q3":("2026Q3","8K")}
for q,(ri,src) in cmp_.items():
    _,_,r,o,n = own[q]
    for m,p,v in (("grp_rev",REV,r),("grp_oi",OI,o),("grp_ni",NI,n)):
        F(m,q,"Q",src,p,v,restated=ri)

# MPC
MP = r"^(More Personal Computing|Revenue|Operating income) \|"
mpc = {  # q: (src, srcq, rev, oi)
 "2023Q1":("10Q","2024Q1","13,260","4,237"),
 "2023Q2":("ER","2024Q2","13,905","4,676"),
 "2023Q3":("10Q","2024Q3","11,278","3,690"),
 "2023Q4":("10Q","2024Q4","14,641","2,962"),
 "2024Q1":("10Q","2024Q1","15,580","4,925"),
 "2024Q2":("ER","2024Q2","15,895","4,923"),
 "2024Q3":("10Q","2024Q3","13,176","3,533"),
 "2024Q4":("10Q","2024Q4","14,651","3,917"),
 "2025Q1":("10Q","2025Q1","13,371","3,526"),
 "2025Q2":("ER","2025Q2","13,451","3,190"),
 "2025Q3":("10Q","2025Q3","13,756","4,163"),
 "2025Q4":("10Q","2025Q4","14,250","3,803"),
 "2026Q1":("10Q","2026Q1","13,192","3,672"),
 "2026Q2":("ER","2026Q2","12,854","2,748"),
}
for q,(src,sq,r,o) in mpc.items():
    F("mpc_rev",q,"Q",src,MP,r,srcq=sq); F("mpc_oi",q,"Q",src,MP,o,srcq=sq)
mcmp = {  # q: (restated_in, src, rev, oi)
 "2024Q1":("2025Q1","10Q","12,604","2,923"),
 "2024Q2":("2025Q2","ER","12,315","2,384"),
 "2024Q3":("2025Q3","10Q","13,176","3,533"),
 "2024Q4":("2025Q4","10Q","14,651","3,917"),
 "2025Q1":("2026Q1","10Q","13,371","3,526"),
 "2025Q2":("2026Q2","ER","13,451","3,190"),
}
for q,(ri,src,r,o) in mcmp.items():
    F("mpc_rev",q,"Q",src,MP,r,restated=ri); F("mpc_oi",q,"Q",src,MP,o,restated=ri)
# D&C
F("dc_rev","2026Q3","Q","8K",r"^Devices and Consumer \|","15,484")
F("dc_oi","2026Q3","Q","8K",r"^Operating income \|","5,357")
F("dc_rev","2025Q3","Q","8K",r"^Devices and Consumer \|","16,001",restated="2026Q3")
F("dc_oi","2025Q3","Q","8K",r"^Operating income \|","5,243",restated="2026Q3")

# Gaming
GM = r"^(Gaming|XBOX) \|"
g = [ # q,kind,src,srcq,raw,restated
 ("2023Q1","Q","10Q","2024Q1","3,607",None),("2023Q1","YTD9","10Q","2024Q1","11,975",None),
 ("2024Q1","Q","10Q","2024Q1","5,451",None),("2024Q1","YTD9","10Q","2024Q1","16,481",None),
 ("2023Q2","YTD12","10K","2024Q2","15,466",None),("2024Q2","YTD12","10K","2024Q2","21,503",None),
 ("2023Q3","Q","10Q","2024Q3","3,919",None),("2024Q3","Q","10Q","2024Q3","5,621",None),
 ("2023Q4","Q","10Q","2024Q4","7,111",None),("2023Q4","YTD6","10Q","2024Q4","11,030",None),
 ("2024Q4","Q","10Q","2024Q4","6,581",None),("2024Q4","YTD6","10Q","2024Q4","12,202",None),
 ("2025Q1","Q","10Q","2025Q1","5,721",None),("2025Q1","YTD9","10Q","2025Q1","17,923",None),
 ("2024Q1","Q","10Q",None,"5,451","2025Q1"),("2024Q1","YTD9","10Q",None,"16,481","2025Q1"),
 ("2025Q2","YTD12","10K","2025Q2","23,455",None),("2024Q2","YTD12","10K",None,"21,503","2025Q2"),
 ("2025Q3","Q","10Q","2025Q3","5,508",None),("2024Q3","Q","10Q",None,"5,621","2025Q3"),
 ("2025Q4","Q","10Q","2025Q4","5,958",None),("2025Q4","YTD6","10Q","2025Q4","11,466",None),
 ("2024Q4","Q","10Q",None,"6,581","2025Q4"),("2024Q4","YTD6","10Q",None,"12,202","2025Q4"),
 ("2026Q1","Q","10Q","2026Q1","5,341",None),("2026Q1","YTD9","10Q","2026Q1","16,807",None),
 ("2025Q1","Q","10Q",None,"5,721","2026Q1"),("2025Q1","YTD9","10Q",None,"17,923","2026Q1"),
 ("2026Q2","YTD12","10K","2026Q2","21,790",None),("2025Q2","YTD12","10K",None,"23,455","2026Q2"),
 ("2026Q3","Q","8K","2026Q3","5,379",None),("2025Q3","Q","8K",None,"5,508","2026Q3"),
]
for q,k,src,sq,raw,ri in g:
    F("gaming_rev",q,k,src,GM,raw,srcq=sq,restated=ri)

# xcs growth (ER table, reported)
XC = r"^(Xbox|XBOX) content and services( revenue)? \|"
for q,raw in [("2024Q1","62%"),("2024Q2","61%"),("2024Q3","61%"),("2024Q4","2%"),("2025Q1","8%"),("2025Q2","13%"),
              ("2025Q3","1%"),("2025Q4","(5)"),("2026Q1","(5)"),("2026Q2","(10)"),("2026Q3","(2)")]:
    F("xcs_g",q,"Q","8K" if q=="2026Q3" else "ER",XC,raw)
# act pts
for q,raw in [("2024Q1","61"),("2024Q2","58"),("2024Q3","53")]:
    F("act_pts",q,"Q","ER",None,raw,phrase=f"driven by {raw} points of net impact from the Activision acquisition")
# xhw growth (decrease; factor -1)
for q,k,src,ph,raw in [
 ("2024Q1","Q","10Q","Xbox hardware revenue decreased 31%","31%"),
 ("2024Q2","YTD12","10K","Xbox hardware revenue decreased 13%","13%"),
 ("2024Q3","Q","10Q","Xbox hardware revenue decreased 29%","29%"),
 ("2024Q4","Q","10Q","Xbox hardware revenue decreased 29%","29%"),
 ("2025Q1","Q","10Q","Xbox hardware revenue decreased 6%","6%"),
 ("2025Q2","YTD12","10K","Xbox hardware revenue decreased 25%","25%"),
 ("2025Q3","Q","10Q","Xbox hardware revenue decreased 29%","29%"),
 ("2025Q4","Q","10Q","Xbox hardware revenue decreased 32%","32%"),
 ("2026Q1","Q","10Q","Xbox hardware revenue decreased 33%","33%"),
 ("2026Q2","YTD12","10K","XBOX hardware revenue decreased 29%","29%"),
 ("2026Q3","Q","10Q","XBOX hardware revenue declined 14%","14%")]:
    F("xhw_g",q,k,src,None,raw,factor=-1,phrase=ph)
# shares
for q,src,raw in [("2024Q1","10Q","7,432,305,794"),("2024Q2","10K","7,433,038,381"),("2024Q3","10Q","7,434,880,776"),("2024Q4","10Q","7,433,982,235"),
   ("2025Q1","10Q","7,432,543,865"),("2025Q2","10K","7,433,166,379"),("2025Q3","10Q","7,432,377,655"),("2025Q4","10Q","7,425,629,076"),
   ("2026Q1","10Q","7,428,434,704"),("2026Q2","10K","7,425,545,491"),("2026Q3","10Q","7,426,194,552")]:
    F("shares_out",q,"PIT",src,r".",raw,factor=0.000001)

metrics = [
 {"id":"grp_rev","label":"集团收入 Total revenue","unit":"百万美元","section":"损益","calc":None},
 {"id":"grp_oi","label":"集团营业利润 Operating income","unit":"百万美元","section":"损益","calc":None},
 {"id":"grp_ni","label":"集团净利润 Net income (GAAP)","unit":"百万美元","section":"损益","calc":None},
 {"id":"mpc_rev","label":"More Personal Computing 分部收入（2024Q1/Q2主值为旧口径，restated值为FY25重组后口径；2026Q3起分部终止）","unit":"百万美元","section":"分部","calc":None},
 {"id":"mpc_oi","label":"More Personal Computing 分部营业利润（口径同上）","unit":"百万美元","section":"分部","calc":None},
 {"id":"mpc_margin","label":"MPC 营业利润率","unit":"%","section":"分部","calc":{"type":"ratio","num":"mpc_oi","den":"mpc_rev"}},
 {"id":"dc_rev","label":"Devices and Consumer 分部收入（新分部，2026Q3起；2025Q3为重述比较值）","unit":"百万美元","section":"分部","calc":None},
 {"id":"dc_oi","label":"Devices and Consumer 分部营业利润（新分部，2026Q3起；2025Q3为重述比较值）","unit":"百万美元","section":"分部","calc":None},
 {"id":"gaming_rev","label":"Gaming / XBOX 收入（2026Q2起原文改名XBOX，口径不变；Q2季度为财年全年YTD12，单季由YTD还原）","unit":"百万美元","section":"分部","calc":None},
 {"id":"gaming_yoy","label":"Gaming / XBOX 收入同比","unit":"%","section":"分部","calc":{"type":"yoy","of":"gaming_rev"}},
 {"id":"xcs_g","label":"Xbox content and services 收入同比增速（reported，原文百分数；2026Q2起写XBOX）","unit":"%","section":"产品","calc":None},
 {"id":"xhw_g","label":"Xbox hardware 收入同比增速（原文均为下降；自然Q2仅财年全年YTD12；2026Q3写XBOX hardware）","unit":"%","section":"产品","calc":None},
 {"id":"act_pts","label":"Activision 并表对 Xbox content and services 增速贡献（百分点）","unit":"百分点","section":"产品","calc":None},
 {"id":"shares_out","label":"期末已发行股份数（10-Q/10-K封面，日期晚于季末）","unit":"百万股","section":"股本","calc":None},
]
pathlib.Path("work/extract/microsoft/parts/metrics.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=1),encoding="utf-8")
for p in pathlib.Path("work/extract/microsoft/parts").glob("facts_*.json"): p.unlink()
by = {}
for f in facts: by.setdefault(f["q"],[]).append(f)
for q,l in by.items():
    pathlib.Path(f"work/extract/microsoft/parts/facts_{q}.json").write_text(json.dumps(l,ensure_ascii=False,indent=1),encoding="utf-8")
print(len(facts),"facts; misses:",errs)
