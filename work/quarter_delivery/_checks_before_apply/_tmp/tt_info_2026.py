import json, re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path("D:/Claude-Workspace/Earnings")
TXT = ROOT / "work/text/taketwo"
OUT = ROOT / "work/extract/taketwo/parts"
def page(fname, p):
    t = (TXT / fname).read_text(encoding="utf-8")
    if p == 0: return t
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    d = {int(parts[i]): parts[i+1] for i in range(1, len(parts)-1, 2)}
    return d[p]
def q(fname, p, start, end):
    body = page(fname, p)
    i = body.find(start); assert i >= 0, (fname, p, start)
    j = body.find(end, i); assert j >= 0, (fname, p, end)
    s = body[i:j+len(end)]
    return re.sub(r"\s+", " ", s).strip()
def it(qq, typ, product, text, speaker, date, fname, p, start, end):
    return {"q": qq, "type": typ, "product": product, "text": text, "speaker": speaker, "date": date,
            "file": fname, "page": p, "quote": q(fname, p, start, end)}
SZ = "Strauss Zelnick（董事长兼CEO）"; LG = "Lainie Goldstein（CFO）"; KS = "Karl Slatoff（总裁）"

# ---------------- 2026Q1 (FY26 Q4 / 10-K) ----------------
T1 = "2026Q1_transcript_Take-Two_Transcript.txt"; P1 = "2026Q1_presentation_Take-Two_Presentation.txt"
Q1 = [
 it("2026Q1","产品数据","侠盗猎车手V","《侠盗猎车手V》累计出货近2.3亿套；《Red Dead Redemption 2》超8500万套，FY26年销量创首发年以来新高",
    SZ,"2026-05",T1,0,"Sales of Grand Theft Auto V advanced further","over 85 million units sold in to date."),
 it("2026Q1","产品数据","NBA 2K26","《NBA 2K26》累计出货超1000万套（较前作增5%）；本季RCS增10%，来自DAU与人均场次提升",
    SZ,"2026-05",T1,0,"NBA 2K26 continued to expand its audience.","games played per user."),
 it("2026Q1","产品数据","Toon Blast","《Toon Blast》同比增约25%，《Color Block Jam》增15%，《Empires & Puzzles》增5%；《Top Eleven》上线16年创单季最佳",
    SZ,"2026-05",T1,0,"Toon Blast grew approximately 25% year over year","after 16 years in market"),
 it("2026Q1","新品管线","WWE 2K26","3月13日发售《WWE 2K26》：RCS同比增20%，比赛场次超8500万（较前作增7%）",
    SZ,"2026-03",T1,0,"On March 13th, 2K and Visual Concepts launched WWE 2K26","compared to WWE 2K25."),
 it("2026Q1","新品管线","Grand Theft Auto VI","FY27除《Grand Theft Auto VI》外再发6款（2手游、3体育、1平台移植）；FY28–29计划22款，含3款全新核心IP",
    KS,"2026-05",T1,0,"We plan to release six additional titles during the fiscal year","three core new IPs, and 13 core existing IPs"),
 it("2026Q1","战略指引","Grand Theft Auto VI","FY27净预订指引80–82亿美元主靠《Grand Theft Auto VI》；RCS持平：《NBA 2K》高个位数增，手游因《Color Block Jam》高基数而降",
    "","2026-05",P1,10,"We project Net Bookings to range from $8 to $8.2 billion","trends will moderate for several of Zynga’s mature mobile titles"),
 it("2026Q1","业绩会问答","Zynga","问手游指引下滑是否保守；Strauss Zelnick（CEO）：不按持续超预期做指引，去年新品今年变老；新手游命中率低，未计入爆款",
    SZ,"2026-05",T1,0,"So it's a very fair question. We had a great year at Zynga.","Hit ratios are just too low."),
 {"q":"2026Q1","type":"分析","product":"NBA 2K","text":"FY26净收入增量主要来自《NBA 2K》+4.17亿、《无主之地》+2.10亿、《Color Block Jam》+2.07亿美元；Q4《NBA 2K》增速回落至10%",
  "speaker":"","date":"2026-03",
  "basis":"10-K p19：FY26净收入+$1,022.8，NBA 2K +$416.9、Borderlands +$210.3、Color Block Jam +$206.6、Toon Blast +$121.9、GTA +$115.1；演示稿p4/p6：Q4 RCS +7%（NBA 2K +10%、手游+7%、GTA Online +5%），全年NBA 2K增超30%；Q4净预订超指引上限，归因GTA系列、多款手游与RDR系列"},
]

# ---------------- 2026Q2 (FY27 Q1) ----------------
T2 = "2026Q2_transcript_Take-Two_Transcript.txt"; P2 = "2026Q2_presentation_Take-Two_Presentation.txt"
Q2 = [
 it("2026Q2","产品数据","NBA 2K26","《NBA 2K26》累计出货超1200万套（较前作增9%）；本季RCS增7%，平均DAU增15%、MyCareer模式DAU增25%、人均场次增35%",
    SZ,"2026-08",T2,0,"To date, the title has sold in over 12 million units","35% increase in average games played per user."),
 it("2026Q2","产品数据","Toon Blast","《Toon Blast》净预订同比增8%；《Words With Friends》增8%、超预期；《Top Eleven》增15%、超预期",
    SZ,"2026-08",T2,0,"Net bookings for Tomb Blast grew 8% over last year.","net bookings increasing 15% year over year"),
 it("2026Q2","新品管线","Grand Theft Auto VI","《Grand Theft Auto VI》预购开局极佳；Rockstar宣布8月27日发布加长版实机演示",
    SZ,"2026-08",T2,0,"Global excitement for the launch of Grand Theft Auto VI continues to build","leading up to the title's November 19th release."),
 it("2026Q2","新品管线","","决定终止一款第三方开发商的未公布作品，本季营业成本因此计入4300万美元减值",
    "","2026-06",P2,4,"Cost of revenue included a $43 million impairment charge","from a third-party \ndeveloper"),
 it("2026Q2","战略指引","","Strauss Zelnick（CEO）：收入约80%来自美国、西欧及少数亚洲国家，将用自研地域定价工具开拓印度、非洲等，目标10年内国际收入反超美国",
    SZ,"2026-08",T2,0,"basically derive about 80% of their revenue","in the other direction because we've grown the overall business."),
 it("2026Q2","战略指引","","Strauss Zelnick（CEO）：主机作品首发时PC占比已可达40–50%；预计3年内低延迟云游戏商用，可将装机基数效应放大10倍",
    SZ,"2026-08",T2,0,"Today, that can be 40% or 50% in a similar situation.","that can 10x the effect of installed base."),
 it("2026Q2","业绩会问答","Grand Theft Auto VI","问预购强劲是否会前移需求；Strauss Zelnick（CEO）：预购空前，但尚未卖出一份、预购可取消，这正是不上调指引的原因",
    SZ,"2026-08",T2,0,"And with regard to pre-orders, our pre-orders are exceptional.","you can cancel a pre-order"),
 it("2026Q2","业绩会问答","Color Block Jam","问手游市场是否放缓；Strauss Zelnick（CEO）：未见消费者收缩，下滑来自《Color Block Jam》高基数，买量成本阶段性承压",
    SZ,"2026-08",T2,0,"No, it's really not what we're seeing.","we don't feel like the consumer is pulling back at all."),
]

# ---------------- 2026Q3 (FY27 Q2) ----------------
R3 = "2026Q3_transcript_Take-Two_Q2FY27_Prepared_Remarks.txt"; T3 = "2026Q3_transcript_Take-Two_Transcript.txt"
P3 = "2026Q3_presentation_Take-Two_Q2FY27_Earnings_Presentation.txt"; K3 = "2026Q3_earnings_Take-Two_8K_XBOX_Publisher_License_Agreement.txt"
Q3 = [
 it("2026Q3","产品数据","侠盗猎车手V","《侠盗猎车手V》累计出货近2.35亿套；GTA系列RCS与GTA+月均会员数均实现两位数增长",
    SZ,"2026-11",R3,2,"Grand Theft Auto V continued to expand its audience","average monthly members for GTA+"),
 it("2026Q3","产品数据","Color Block Jam","《Color Block Jam》净预订较去年峰值降两位数；《Toon Blast》增4%，《Words With Friends》借电视节目联动增6%",
    SZ,"2026-11",R3,3,"As we had anticipated, Net Bookings for Color Block Jam","drove Net Bookings growth of 6%."),
 it("2026Q3","产品数据","NBA 2K27","《NBA 2K27》累计出货超400万套；称首发窗口竞品扎堆，预计下半年靠主题赛季与全新大学篮球内容提速",
    SZ,"2026-11",R3,2,"which has sold over 4 million","innovation within MyTeam."),
 it("2026Q3","新品管线","Grand Theft Auto VI","《Grand Theft Auto VI》加长版实机演示在Netflix首播，成该平台当周观看最多内容，首4天吸引3100万观众",
    SZ,"2026-11",R3,2,"marketing for \nthe title is well underway","in just its first four days"),
 it("2026Q3","新品管线","","9月28日与微软签新的长期Xbox发行授权协议（9月17日生效），覆盖全部Xbox设备，取代此前所有Xbox授权协议",
    "","2026-09",K3,1,"On September 28, 2026, Take-Two Interactive Software, Inc.","existing XBOX publisher license agreements with Microsoft."),
 it("2026Q3","战略指引","Grand Theft Auto VI","《Grand Theft Auto VI》预购远超初始预期仍不上调全年指引；GTA系列RCS增长主要靠含附加内容的终极版销售",
    "","2026-11",P3,8,"Pre-orders for Grand Theft Auto VI are tracking far above","which includes add-on content;"),
 it("2026Q3","业绩会问答","Grand Theft Auto VI","问《Grand Theft Auto VI》次年能否续增；Strauss Zelnick（CEO）：不给FY28指引，将建新基数，靠新IP、云游戏、新地区与并购",
    SZ,"2026-11",T3,0,"Tempting as it is, Doug, I'm not going to give you guidance for fiscal 2028 today.","We think there are selective opportunities going forward"),
 {"q":"2026Q3","type":"分析","product":"无主之地4","text":"本季净预订下滑主因去年同期《无主之地4》《四海兄弟：故乡》首发高基数及《NBA 2K27》低于预期；10-Q称两系列净收入分别减1.28亿、5630万美元",
  "speaker":"","date":"2026-09",
  "basis":"10-Q p14：三个月Net Bookings 1,601.3 vs 1,960.5（-18.3%），下降主因Borderlands、NBA 2K、Mafia、Color Block Jam、Match Factory!，GTA系列部分抵消；10-Q p15：净收入Borderlands -$128.0、Mafia -$56.3、Color Block Jam -$31.4、Match Factory! -$21.9；Prepared Remarks p1/p5：NBA 2K27首发净预订居系列第二但低于预测，RCS -9%（指引-5%）主因NBA 2K"},
]
for name, items in [("2026Q1", Q1), ("2026Q2", Q2), ("2026Q3", Q3)]:
    for x in items:
        lim = 90 if re.search(r"《[^》]*[A-Za-z]{4,}[^》]*》", x["text"]) else 80
        print(name, x["type"], len(x["text"]), "LONG" if len(x["text"]) > lim else "", x["text"])
    (OUT / f"info_{name}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
