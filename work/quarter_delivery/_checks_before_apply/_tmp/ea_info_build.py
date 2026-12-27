import json, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
P = pathlib.Path(r"D:/Claude-Workspace/Earnings/work/extract/ea/parts")
TR1 = "2025Q1_transcript_Electronic Arts_Transcript.txt"; PR1 = "2025Q1_earnings_Electronic Arts_ea_PressRelease.txt"
TR2 = "2025Q2_transcript_Electronic Arts_Transcript.txt"
PR3 = "2025Q3_earnings_Electronic Arts_ea_PressRelease.txt"; Q3 = "2025Q3_earnings_Electronic Arts_10Q.txt"
PR4 = "2025Q4_earnings_Electronic Arts_ea_PressRelease.txt"; Q4 = "2025Q4_earnings_Electronic Arts_10Q.txt"
PR5 = "2026Q1_earnings_Electronic Arts_ea_PressRelease.txt"
Q6 = "2026Q2_earnings_Electronic Arts_10Q.txt"
AW = "Andrew Wilson（CEO）"; SC = "Stuart Canfield（CFO）"
def it(q, t, prod, text, sp, date, f=None, pg=None, quote=None, basis=None):
    d = {"q": q, "type": t, "product": prod, "text": text, "speaker": sp, "date": date}
    if t == "分析": d["basis"] = basis
    else: d.update({"file": f, "page": pg, "quote": quote})
    return d
D = {}
D["2025Q1"] = [
 it("2025Q1","产品数据","FC Mobile","《FC Mobile》新增玩家与DAU同比均增超20%，靠本地化运营、上季上线的网页商店与年度最佳球队活动",AW,"2025-03",TR1,0,
    "FC Mobile continues to exceed our expectations with engagement and acquisition up year over year as a result of our continued focus on hyper-culturalization, a web store launch last quarter driving more meaningful net bookings, and our successful Team of the Year program. New player acquisition and daily active users were up over 20% year over year."),
 it("2025Q1","产品数据","EA SPORTS College Football","美式橄榄球（《Madden NFL》+《College Football》）FY25主机/PC游戏时长增68%，net bookings超10亿美元、同比增超70%",AW,"2025-03",TR1,0,
    "Plays across Madden NFL and college football across console and PC grew double digits, and hours played were up 68%, leading to net bookings of over $1 billion, up over 70% year over year."),
 it("2025Q1","产品数据","The Sims","《模拟人生》系列Q4 net bookings同比增超30%，25周年庆与旧作重发带动玩家回流，休闲付费用户购买率提升",SC,"2025-03",TR1,0,
    "The Sims franchise delivered over 30% net bookings growth in Q4, driven by the 25th birthday celebrations that reignited player engagement and accelerated re-engagement across the community. The re-release of legacy titles, combined with targeted updates aligned to our broader franchise roadmap, drove higher attach rates, particularly among casual spenders."),
 it("2025Q1","新品管线","双影奇境","Hazelight新IP《双影奇境》3月上线后超预期，截至5月销量近400万份",AW,"2025-05",TR1,0,
    "This incredible title overperformed our expectations, captured global attention, and to date has reached nearly 4 million units sold."),
 it("2025Q1","新品管线","战地风云","《战地风云》新作测试计划Battlefield Labs报名超60万人、内容观看3.5亿次，将扩至亚洲，维持FY26发售",AW,"2025-05",TR1,0,
    "Over 600,000 players have signed up for Labs to date, alongside an amazing 350 million views of the Battlefield content since our announcement. Based on this incredible global demand, we're expanding Labs by inviting more players across Europe and North America and will begin to include Asia."),
 it("2025Q1","战略指引","Apex 英雄","Stuart Canfield（CFO）：FY26指引假设《Apex 英雄》net bookings同比降约40%，上半年拖累更重、下半年降幅收窄",SC,"2025-05",TR1,0,
    "Second, while APEX Legends is tracked in line with our expectations the past two quarters, our FY26 guide assumes an approximately 40% year-over-year decline in net bookings. We expect stronger headwinds in the first half of the fiscal year, followed by more moderate declines in the back half."),
 it("2025Q1","业绩会问答","EA SPORTS FC","问：世界杯对《EA SPORTS FC》影响？Wilson：世界杯是获客与参与利器，上届世界杯北美玩家增长50%，2026年北美主办有上行空间",AW,"2025-05",TR1,0,
    "Relative to it being in North America, The last time we came through a World Cup, we actually grew our player base here by 50%. And so we think that's a really big opportunity for us."),
 it("2025Q1","分析","","FY25实时服务net bookings降2%：《Apex 英雄》拖累约4个百分点、《EA SPORTS FC》UT 12–1月疲软约3个点，美式橄榄球UT部分抵消","","2025-03",
    basis="逐字稿Canfield：Live services net bookings $5.34B down 2%, ~4-point headwind from Apex Legends, ~3-point headwind from December and January softness in FC Ultimate Team, partially offset by American football；10-K：LS net bookings $5,338m -2%，Apex extra content与global football UT下滑，College Football 25 UT抵消；10-K：live services占FY25净收入73%"),
]
D["2025Q2"] = [
 it("2025Q2","产品数据","FC Mobile","《FC Online》net bookings同比双位数增长；《FC Mobile》创单季纪录，安装量超5000万、DAU同比增长",AW,"2025-06",TR2,0,
    "In global football, player engagement remains strong with net bookings up year over year with FC Online up double digits and FC Mobile having a record quarter. Community events like Team of the Season, Immortals and Shapeshifters created high impact engagement across HD and mobile. FC Mobile led engagement with over 50 million installs and DAU growth year over year"),
 it("2025Q2","产品数据","EA SPORTS F1 25","《EA SPORTS F1 25》net bookings同比增27%，得益于与电影《F1：狂飙飞车》联动及操控、生涯模式改进",AW,"2025-06",TR2,0,
    "Building on our collaboration with Apple through F1 the Movie, we merged cinematic content with our interactive F1 experience. This partnership amplified excitement and extended the reach of EA Sports F125. Coupled with innovative gameplay advancements from refined physics and handling to an enhanced career mode, the title delivered a 27% year-over-year increase in net bookings."),
 it("2025Q2","产品数据","Apex 英雄","《Apex 英雄》Q1 net bookings环比持平，靠内容更新与新功能Legend Locker，新玩家和休闲玩家留存明显改善",SC,"2025-06",TR2,0,
    "Apex Legends delivered encouraging momentum in Q1. Net bookings were flat sequentially, driven by strong operational execution, content innovation, and a successful introduction of Legend Locker. Engagement trends improved significantly, fueled by strong retention, particularly among new and casual players"),
 it("2025Q2","新品管线","College Football 26","《College Football 26》上线初期核心竞技玩家留存强、UT参与深度超去年同期；《Madden NFL 26》8月14日发售",AW,"2025-07",TR2,0,
    "While it's early, College Football 26 is delivering strong competitive cohort retention. As a result, we are seeing deeper engagement in Ultimate Team versus prior year life to date. This momentum sets the stage for the next Madden NFL launching worldwide August 14th."),
 it("2025Q2","新品管线","skate.","《skate.》测试注册玩家超100万，与《战地风云6》均按计划年内上线",AW,"2025-07",TR2,0,
    "Looking ahead, we remain firmly on track to launch Skate and Battlefield 6 this year. We've reached over a million registered players for the Skate playtest as we prepare for launch."),
 it("2025Q2","战略指引","EA SPORTS College Football","Stuart Canfield（CFO）：《College Football 25》首周售出约半数属积压需求，今年回归常态，Q2美式橄榄球拖累8个点，下半年恢复增长",SC,"2025-07",TR2,0,
    "This drove an atypical phasing of net bookings with around 50% of units sold occurring in the first week. This year, we're approaching the title with a more normalized demand curve, similar to our broader sports title's historical patterns, leading to a tougher comp for frontline sales. While it's still early, we're encouraged by strong retention positive player sentiment, and healthy live service performance. As a result, we expect college football full game sales to be a headwind in the quarter, partially offset by the growth of Madden NFL 26. Putting it all together, we expect the American football ecosystem to be an eight-point headwind year over year for the quarter, with the ecosystem returning to growth in the second half of the fiscal year."),
 it("2025Q2","战略指引","EA SPORTS FC 26","Stuart Canfield（CFO）：《EA SPORTS FC 26》豪华版内容改为更长周期发放、主要在Q3确认，Q2少约4个百分点，目的是为玩家提供更长线价值",SC,"2025-07",TR2,0,
    "This includes a four-point headwind related to phasing of the EA Sports FC Deluxe Edition content, which will largely be recognized in Q3. Our deliberate change in approach is part of our community-centric strategy to deliver more value for players over a longer period of time."),
 it("2025Q2","业绩会问答","战地风云6","问：《战地风云6》营销有何不同？Wilson：投入超过以往任何一作，把战地当平台而非单品打造，4个工作室已开发4年",AW,"2025-07",TR2,0,
    "We've been investing more behind this battlefield than any battlefield product before it. And really the big reason for that is this isn't just a product. We're really building out Battlefield as a platform. And you'll hear a lot more about this in just two days' time. And you'll see a lot more about it in two days' time. And all will become more clear about the nature of our investment over the last four years with four studios building against this launch to date."),
]
D["2025Q3"] = [
 it("2025Q3","产品数据","Madden NFL 26","《Madden NFL 26》本季net bookings同比增长，老玩家回流","","2025-09",PR3,1,
    "EA SPORTS Madden NFL 26 delivered net bookings growth year-over-year in the quarter, with players returning to the title."),
 it("2025Q3","产品数据","Apex 英雄","《Apex 英雄》财年Q2 net bookings同比重回增长、增幅达双位数，新玩法带动参与加深","","2025-09",PR3,1,
    "Apex Legends returned to net bookings growth on a year-over-year basis in Q2, growing double digits, as the team continues to deliver new experiences that drove deeper engagement."),
 it("2025Q3","产品数据","EA SPORTS FC 26","《EA SPORTS FC 26》主机/PC版本季net bookings剔除豪华版内容确认时点差异后，较《EA SPORTS FC 25》同比中个位数增长","","2025-09",PR3,1,
    "EA SPORTS FC 26 HD net bookings were up mid single digits year-over-year versus EA SPORTS FC 25 HD net bookings in the quarter, after adjusting for differences in deluxe edition content timing."),
 it("2025Q3","新品管线","战地风云6","《skate.》与《战地风云6》相继上线，公司称首发成功，体现以社区为中心的长线运营战略","","2025-10",PR3,1,
    "The successful launches of skate. (https://x.com/skate/status/1975229570807890000) and Battlefield 6 (https://www.ea.com/news/battlefield-6-shatters-records) - underscore the strength of EA’s long-term strategy to build community-driven experiences centered on creativity, connection, and long-term growth."),
 it("2025Q3","战略指引","","9月28日EA与PIF、Silver Lake、Affinity组成的财团签约，以每股210美元现金被收购私有化，预计FY27 Q1完成","","2025-09",Q3,17,
    "Parent and Merger Sub are entities formed by an investor consortium comprised of The Public Investment Fund (“PIF”), private investment funds affiliated with Silver Lake Group, L.L.C. (“Silver Lake”), and private investment funds affiliated with Affinity Partners (“Affinity,” and, together with PIF and Silver Lake, the “Consortium”). Under the terms of the Merger Agreement, each share of our common stock (other than shares held by the Company, Parent or Merger Sub, and shares owned by stockholders who have properly exercised appraisal rights) will convert into the right to receive $ 210 per share in cash, without interest (the “Merger”). The Merger is expected to close in the first quarter of fiscal 2027"),
 it("2025Q3","战略指引","","因私有化交易待完成，EA自本季起不再召开业绩电话会，也不再提供业绩指引","","2025-10",PR3,1,
    "Given the pending transaction, Electronic Arts will not be hosting an earnings conference call this quarter, and will no longer provide forward-looking guidance."),
 it("2025Q3","分析","","net bookings降13%主因《College Football 25》高基数（全游戏-16%）与《EA SPORTS FC 26》豪华版内容延至Q3，《Apex 英雄》转增","","2025-09",
    basis="10-Q：net bookings $1,818m -13%，主因College Football与global football下滑，Split Fiction与Madden抵消；LS net bookings $1,118m -10%，global football UT与College Football UT下滑，Apex extra content增长抵消；全游戏net bookings $700m -16%；2025Q2逐字稿Canfield：FC豪华版内容约4个点移至Q3、美式橄榄球Q2拖累8个点"),
]
D["2025Q4"] = [
 it("2025Q4","产品数据","战地风云6","《战地风云6》上线首季创下系列玩家参与度新纪录","","2025-12",PR4,1,
    "Battlefield™ 6 was the best-selling shooter title of 2025, setting new franchise engagement records."),
 it("2025Q4","产品数据","EA SPORTS FC","《EA SPORTS FC》系列Q3 net bookings剔除豪华版内容时点因素后同比高个位数增长，靠Ultimate Team与《FC Mobile》","","2025-12",PR4,1,
    "EA SPORTS FC™ net bookings increased high single digits year-over-year in Q3, excluding the benefit of deluxe edition content timing, driven by strength in Ultimate Team™ and FC Mobile."),
 it("2025Q4","产品数据","Apex 英雄","《Apex 英雄》财年Q3 net bookings继续同比双位数增长，来自新功能与活动","","2025-12",PR4,1,
    "Apex Legends™ momentum continued in Q3 with net bookings up double-digits year-over-year driven by innovative new features and events."),
 it("2025Q4","战略指引","","12月22日EA股东特别会议批准私有化协议，交易仍待HSR反垄断、CFIUS等监管审批","","2025-12",Q4,12,
    "At a special meeting of stockholders held on December 22, 2025, the Company’s stockholders approved the Merger Agreement and the transactions contemplated thereby. The Merger is still subject to other closing conditions, including the expiration or termination of the applicable waiting period under the Hart-Scott-Rodino Antitrust Improvements Act of 1976, as amended, and the receipt of certain other specified regulatory approvals, including other applicable U.S. and foreign antitrust approvals, approval by the Committee of Foreign Investment in the United States (“CFIUS”)"),
 it("2025Q4","分析","","创纪录net bookings靠《战地风云6》：全游戏+80%、实时服务+20%（《EA SPORTS FC》UT与《战地风云6》内购）；大额递延使GAAP收入仅+1%","","2025-12",
    basis="10-Q：net bookings $3,046m +38%，主因Battlefield 6与global football；LS net bookings $1,904m +20%，global football UT与Battlefield 6 extra content增长，College Football UT与The Sims 4下滑；全游戏net bookings $1,142m +80%；递延净收入变动+1,145（上年+332）；净收入1,901 vs 1,883"),
]
D["2026Q1"] = [
 it("2026Q1","产品数据","战地风云6","《战地风云6》为系列单财年表现最好的一作，创下多项系列财年纪录","","2026-03",PR5,1,
    "Battlefield 6 was the best performing Battlefield in a fiscal year setting numerous franchise fiscal year records."),
 it("2026Q1","产品数据","EA SPORTS FC 26","全球足球系列FY26 net bookings同比中个位数增长，《EA SPORTS FC 26》《FC Online》《FC Mobile》均增长","","2026-03",PR5,1,
    "Global Football net bookings was up mid-single-digits for FY26 with growth across EA SPORTS FC 26, FC Online, and FC Mobile."),
 it("2026Q1","产品数据","Apex 英雄","《Apex 英雄》Q4为FY26内net bookings最高的季度，参与与变现持续改善，全年net bookings同比双位数增长","","2026-03",PR5,1,
    "Apex Legends delivered its strongest net bookings quarter of the fiscal year in Q4 reflecting continued momentum as engagement and monetization continue to improve. For FY26, Apex Legends net bookings finished up double digits year-over-year."),
 it("2026Q1","战略指引","","Andrew Wilson（CEO）：私有化债务融资已完成且投资者认购踊跃，与监管沟通顺利，仅剩少数审查，期待完成交易",AW,"2026-05",PR5,1,
    "With the recent completion of a debt process that was met with strong investor demand and our ongoing constructive engagement with regulators, we look ahead to closing the transaction and the opportunities it will unlock."),
 it("2026Q1","分析","","FY26 net bookings 80.26亿美元高于年初指引上限80亿：《战地风云6》与全球足球驱动，《Apex 英雄》由假设降约40%转为双位数增长","","2026-03",
    basis="新闻稿：FY26 net bookings $8.026B +9%；Apex FY26 net bookings up double digits；2025Q1新闻稿FY26指引$7.600–8.000B；2025Q1逐字稿Canfield：FY26指引假设Apex net bookings降约40%；10-K：增长主因Battlefield 6与global football，College Football、Dragon Age与The Sims下滑抵消"),
 it("2026Q1","分析","","实时服务占净收入由FY25的73%降至71%：《战地风云6》拉动全游戏net bookings+19%，实时服务仅+5%","","2026-03",
    basis="10-K FY26：digital live services and other net revenue占比71%（FY25 10-K为73%）；LS net bookings $5,630m +5%，global football与Battlefield 6 extra content增长，College Football UT与The Sims 4下滑；全游戏net bookings $2,396m +19%，主因Battlefield 6"),
]
D["2026Q2"] = [
 it("2026Q2","新品管线","EA SPORTS UFC 6","《EA SPORTS UFC 6》本季发售，与FC全游戏销售增长一起带动全游戏net bookings同比增9%","","2026-06",Q6,14,
    "Full game net bookings were $233 million for the three months ended June 30, 2026, and increased $19 million, or 9 percent, as compared to the three months ended June 30, 2025, primarily due to a year-over-year increase in sales in EA SPORTS FC and the release of EA SPORTS UFC 6 , partially offset by Split Fiction."),
 it("2026Q2","战略指引","","截至2026年7月30日私有化所需监管审批已全部取得，EA预计8月4日收盘前后完成交割","","2026-07",Q6,9,
    "As of July 30, 2026, all regulatory approvals required to complete the Merger have been obtained. Electronic Arts currently expects the Merger to close on or about the close of trading on August 4, 2026."),
 it("2026Q2","分析","","net bookings增4%靠《Apex 英雄》内购与《战地风云6》全游戏及内购，抵消《双影奇境》高基数；《EA SPORTS FC》UT内购同比下滑","","2026-06",
    basis="10-Q：net bookings $1,349m +4%，主因Apex Legends extra content与Battlefield 6全游戏及extra content，Split Fiction下滑抵消；LS net bookings $1,116m +3%，Apex extra content增长，EA SPORTS FC UT下滑抵消"),
]
for q, items in D.items():
    for x in items:
        lim = 80
        import re
        if re.search(r"《[^》]*[A-Za-z]{4,}[^》]*》", x["text"]): lim = 90
        if len(x["text"]) > lim: print("LONG", q, len(x["text"]), x["text"])
    (P / f"info_{q}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(q, len(items))
