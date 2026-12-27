import json, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
P = pathlib.Path("D:/Claude-Workspace/Earnings/work/extract/microsoft/parts")
SN = "Satya Nadella（董事长兼CEO）"; AH = "Amy Hood（CFO）"
T1 = "2026Q1_transcript_Microsoft_Transcript.txt"
T2 = "2026Q2_transcript_Microsoft_Transcript.txt"
T3 = "2026Q3_transcript_Microsoft_TranscriptQandAFY27Q1.txt"
def it(q, typ, prod, text, sp, date, f, quote, page=0, basis=None):
    d = {"type": typ, "product": prod, "text": text, "speaker": sp, "date": date,
         "file": f if basis is None else "", "page": page, "quote": quote if basis is None else "", "q": q}
    if basis: d["basis"] = basis
    return d
data = {
"2026Q1": [
 it("2026Q1","产品数据","Xbox","Nadella：本季Xbox月活用户数与游戏串流时长均创历史纪录（2026-04-29业绩会）",SN,"2026-04-29",T1,
    "We set new records for monthly Xbox active users in the quarter as well as game streaming hours."),
 it("2026Q1","战略指引","Game Pass","Nadella：Xbox团队重新聚焦核心粉丝与玩家，上周的Game Pass调整即是回应用户反馈之举（2026-04-29）",SN,"2026-04",T1,
    "And you also see this in Xbox where the team is recommitting to our core fans and players and shaping the future of play. Last week's Game Pass changes are one example of how we are staying responsive to customer feedback."),
 it("2026Q1","战略指引","Game Pass","Hood指引下季内容与服务下滑低双位数：上年同期第一方内容强，叠加Game Pass近期调价；硬件继续下滑（2026-04-29）",AH,"2026-04-29",T1,
    "And in Xbox content and services, We expect revenue to decline in the low teens, reflecting a prior year comparable that benefited from strong first-party content, as well as the recent price changes for Xbox Game Pass, as we focus on delivering more value to gamers. Hardware revenue should decline year over year."),
 it("2026Q1","分析","Xbox","连续两季内容服务-5%（均归因上年同期第一方强）、硬件-33%；游戏减值及相关费用继上季后再推MPC费用+7%",
    "","2026-04-29","","",basis="10-Q 2026Q1 p19：Xbox content and services revenue decreased 5%; Xbox hardware revenue decreased 33%; Operating expenses increased $259 million or 7% driven by impairment and other related expenses in our Gaming business；2025Q4：内容服务-5%、硬件-32%；Hood指引：decline in the low teens ... recent price changes for Xbox Game Pass"),
 it("2026Q1","分析","Xbox","收入降而毛利升：游戏收入-7%，但10-Q称MPC毛利+6%由搜索和游戏驱动，或与主机销量下滑、高毛利内容占比上升有关",
    "","2026-04-29","","",basis="10-Q 2026Q1 p19：Gaming revenue decreased $380 million or 7%；Gross margin increased $405 million or 6% driven by growth in Search advertising and Gaming；Xbox hardware revenue decreased 33% driven by lower volume of consoles sold；Hood：gross margin percentage increased ... driven by sales mix shift to higher margin businesses"),
],
"2026Q2": [
 it("2026Q2","战略指引","Xbox","Nadella：正对Xbox内容组合、平台和运营做必要决策以重置业务，凭借业内最佳IP与全球工作室，预计2027财年恢复增长",SN,"2026-07-29",T2,
    "When it comes to Xbox, we are making the necessary decisions required across our content portfolio, platform and operations to reset the business for long-term growth. We have the best IP in the industry and talented studios around the world and believe we can bring these strengths together and expect to return the business to growth in fiscal 2027."),
 it("2026Q2","战略指引","Xbox","Hood指引下季（7-9月）Xbox内容与服务中个位数下滑，硬件收入继续同比下滑（2026-07-29）",AH,"2026-07-29",T2,
    "and in Xbox content and services, we expect revenue to decline in the mid-single digits. Hardware revenue should decline year over year."),
 it("2026Q2","分析","Xbox","内容服务-10%，略好于上季给的低双位数降幅指引（当时计入Game Pass调价）；全财年Game Pass仍增长，硬件-29%",
    "","2026-07-29","","",basis="Hood 2026-07-29：Xbox content and services revenue decreased 10% against a prior year comparable that benefited from strong first-party content performance；2026Q1 Hood指引：decline in the low teens ... recent price changes for Xbox Game Pass；10-K 2026Q2 p17：XBOX content and services revenue decreased 5% ... offset in part by growth in XBOX Game Pass. XBOX hardware revenue decreased 29%"),
 it("2026Q2","分析","Xbox","重置落地：Gaming更名XBOX同季计提XBOX遣散费与减值（金额未披露），减值已连续三季；毛利率因动视无形资产摊销减少而上升",
    "","2026-07-29","","",basis="10-K 2026Q2 p14：XBOX (formerly Gaming)；ER 2026Q2 p1：partially offset by severance expense and impairment charges in XBOX；2025Q4/2026Q1 10-Q：impairment (and other related expenses) in our Gaming business；Hood：gross margin percentage increased year over year, driven by lower amortization from the Activision acquisition"),
],
"2026Q3": [
 it("2026Q3","产品数据","我的世界","《我的世界》本季参与度和收入均创历史新高；《魔兽世界》迎来系列史上规模最大的测试（2026-10-28业绩会）",SN,"2026-10-28",T3,
    "Minecraft delivered a record quarter, reaching all-time highs in both engagement and revenue, while World of Warcraft had its largest beta in franchise history."),
 it("2026Q3","新品管线","使命召唤：现代战争 4","《使命召唤：现代战争 4》10月发售，获系列十余年来最佳评价；第三方《Grand Theft Auto VI》11月登陆XBOX",SN,"2026-10",T3,
    "We enter the holiday season with one of our strongest first and third-party line ups in years, including Modern Warfare 4 which launched last week to the best reviews for a Call of Duty game in more than a decade, and Grand Theft Auto VI which is coming to XBOX next month."),
 it("2026Q3","战略指引","XBOX","Hood指引下季XBOX内容与服务增长中至高个位数，靠第一、三方新品上线；本财年增速Q2最高、Q3放缓、Q4再放缓",AH,"2026-10-28",T3,
    "And in XBOX content and services, we expect revenue growth to be in the mid to high-single digits, up sequentially driven by the timing of content launches across both third- and first-party. With content launch patterns through the year, we expect growth to be strongest in the second quarter, with some deceleration in Q3 and further moderation in Q4."),
 it("2026Q3","分析","Game Pass","驱动反转：内容服务-2%，第一方内容转为增长，拖累改为第三方内容与Game Pass（此前Game Pass是抵消项）；硬件降幅收窄至-14%",
    "","2026-10-28","","",basis="10-Q 2026Q3 p45：XBOX content and services revenue decreased 2% driven by declines in third-party content and XBOX Game Pass, offset in part by growth in first-party content. XBOX hardware revenue declined 14%；10-K 2026Q2：offset in part by growth in XBOX Game Pass，硬件-29%；2026Q1 硬件-33%；2026Q1 Game Pass调价"),
 it("2026Q3","分析","XBOX","重置后费用回落：MPC取消、XBOX并入新设的Devices and Consumer分部，该分部费用-3%由XBOX驱动，动视无形资产摊销减少推高利润率",
    "","2026-10-28","","",basis="10-Q 2026Q3 p8：creating ... the Devices and Consumer segment；Hood 2026-10-28：operating expenses decreased 3%, driven by XBOX ... operating margins increased ... driven by lower amortization of intangible assets from the Activision acquisition；2026Q2：XBOX遣散费与减值"),
],
}
for q, items in data.items():
    for x in items: print(q, len(x["text"]), x["text"])
    (P / f"info_{q}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
