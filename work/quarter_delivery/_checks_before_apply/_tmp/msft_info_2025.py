import json, sys
sys.stdout.reconfigure(encoding="utf-8")
T = lambda q: f"{q}_transcript_Microsoft_Transcript.txt"
H = "Satya Nadella（董事长兼CEO）"; A = "Amy Hood（CFO）"
def it(q, type_, product, text, speaker, date, file="", page=0, quote="", basis=None):
    d = {"type": type_, "product": product, "text": text, "speaker": speaker, "date": date,
         "file": file, "page": page, "quote": quote, "q": q}
    if basis: d["basis"] = basis
    return d
D = {}
q = "2025Q1"
D[q] = [
 it(q,"产品数据","Game Pass","PC Game Pass收入同比增长超45%；季末微软在Xbox与PlayStation商店的预购和预装量均居发行商首位",H,"2025-03",T(q),0,
    "We ended the quarter as the top publisher by pre-orders and pre-installs on both Xbox and PlayStation Store. PC Game Pass revenue increased over 45% year over year."),
 it(q,"产品数据","Xbox云游戏","云游戏本季游玩时长首破1.5亿小时创纪录（上季1.4亿），4月登陆LG电视；Play Anywhere主机/PC通玩游戏超1000款",H,"2025-04",T(q),0,
    "With Xbox Play Anywhere, players now can access more than 1,000 games they can play across console and PC. And just last week, we brought cloud gaming to LG TVs. Cloud Gaming set a new record, surpassing 150 million hours played for the first time this quarter."),
 it(q,"产品数据","我的世界","《我的世界》同名电影成为年内票房最高影片，上映后游戏周活用户同比增长超75%",H,"2025-04",T(q),0,
    "Finally, it's fantastic to see the success of the Minecraft movie, which is the top-grossing film of the year. In addition to monetizing our IP in new ways, we have seen a 75% plus increase in weekly active users of the game year over year since the release."),
 it(q,"战略指引","Xbox","Nadella：把AI融入Xbox，推出提供游戏内协助和教练的Copilot游戏助手，以及可实时生成玩法的Muse模型（2025-04-30）",H,"2025-04-30",T(q),0,
    "We're also integrating AI across the Xbox. New co-pilot for gaming is a personalized gaming companion that provides in-game assistant and expert coaching, and our first-of-its-kind Muse model can generate gameplay in real time."),
 it(q,"战略指引","Xbox","Hood指引下季（4-6月）内容与服务增长高个位数、由第一方内容驱动，游戏收入增长中个位数（2025-04-30）",A,"2025-04-30",T(q),0,
    "We expect revenue growth to be in the mid-single digits. We expect Xbox content and services revenue growth to be in the high single digits, driven by first-party content."),
 it(q,"分析","Xbox","内容服务+8%（上季+2%），由Game Pass、《使命召唤》《我的世界》驱动；硬件降幅收窄至-6%（上季-29%）；Hood称游戏毛利率改善",
    "","2025-04-30",basis="10-Q 2025Q1 p20：Xbox content and services revenue increased 8% driven by growth in Xbox Game Pass, Call of Duty, and Minecraft. Xbox hardware revenue decreased 6%；Hood 2025-04-30：Gross margin percentage increased two points year over year, driven by strong execution on margin improvement in search and gaming；2024Q4 内容服务+2%、硬件-29%"),
]
q = "2025Q2"
D[q] = [
 it(q,"产品数据","Game Pass","Game Pass年收入首次接近50亿美元；本财年经云端串流的游玩时长超5亿小时",H,"2025-07-30",T(q),0,
    "We surpassed over 500 million hours of gameplay streamed via the cloud this year, and Game Pass annual revenue was nearly $5 billion for the first time."),
 it(q,"产品数据","使命召唤：黑色行动 6","《使命召唤：黑色行动 6》玩家超5000万、总游玩时长超20亿小时，Nadella称该系列从未如此强势",H,"2025-07-30",T(q),0,
    "The Call of Duty franchise has never been stronger. 50 million people have played Black Ops 6. Total hours surpassed 2 billion."),
 it(q,"产品数据","我的世界","《我的世界》本季月活与收入均创纪录，主要受益于同名电影",H,"2025-06",T(q),0,
    "Minecraft saw record monthly active usage and revenue this quarter, thanks in large part to the success of the Minecraft movie."),
 it(q,"新品管线","上古卷轴IV：湮灭重制版","凭《极限竞速：地平线 5》《上古卷轴IV：湮灭重制版》成功发售，本季成为Xbox和PlayStation双平台第一大发行商；在研游戏近40款",H,"2025-06",T(q),0,
    "We are now the top publisher on both Xbox and PlayStation this quarter with successful launches of Forza Horizon 5 and Oblivion Remastered. The Call of Duty franchise has never been stronger. 50 million people have played Black Ops 6. Total hours surpassed 2 billion. Minecraft saw record monthly active usage and revenue this quarter, thanks in large part to the success of the Minecraft movie. and we have nearly 40 games in development"),
 it(q,"战略指引","Xbox","Hood指引下季（7-9月）因上年同期基数高，内容与服务中个位数下滑，游戏收入中至高个位数下滑（2025-07-30）",A,"2025-07-30",T(q),0,
    "And in gaming, we expect revenue to decline in the mid to high single digits. Against a strong prior year comparable, we expect Xbox content and services revenue to decline in the mid single digits."),
 it(q,"分析","Xbox","内容服务增速逐季加快（+2%→+8%→+13%），本季靠第一方内容与Game Pass；全财年硬件-25%，收入结构持续向内容服务倾斜",
    "","2025-07-30",basis="Hood 2025-07-30：Xbox content and services revenue increased 13% ... driven by better-than-expected performance from first-party content and Xbox Game Pass；10-K FY25 p17：Xbox hardware revenue decreased 25% driven by lower volume of consoles sold；2024Q4 +2%、2025Q1 +8%"),
]
q = "2025Q3"
D[q] = [
 it(q,"产品数据","我的世界","《我的世界》月活用户达1.55亿创历史新高；游戏内容与服务收入创同期纪录",H,"2025-09",T(q),0,
    "reaching 155 million monthly active users in Minecraft, an all-time high, and set new record for overall content and services revenue for the quarter."),
 it(q,"新品管线","天外世界2","本季推出获好评的《Keeper》《忍者龙剑传4》《天外世界2》",H,"2025-10",T(q),0,
    "We launched critically acclaimed games like Keeper, Ninja Gaiden 4, and Outer Worlds 2"),
 it(q,"战略指引","Xbox Ally","Nadella：游戏聚焦高利润的内容与服务、覆盖每个终端；Xbox Ally掌机两周前上市反响好，PC端玩家数创纪录（2025-10-29）",H,"2025-10-29",T(q),0,
    "And finally, in gaming, we expanded our reach across every endpoint focused on our high margin content and services. We launched critically acclaimed games like Keeper, Ninja Gaiden 4, and Outer Worlds 2, reaching 155 million monthly active users in Minecraft, an all-time high, and set new record for overall content and services revenue for the quarter. We also saw a great response to Xbox Ally launch two weeks ago and set new records for players on PCs."),
 it(q,"战略指引","Xbox","Hood指引下季内容与服务低至中个位数下滑：上年同期第一方表现强，订阅增长部分抵消；硬件继续同比下滑（2025-10-29）",A,"2025-10-29",T(q),0,
    "And in Xbox content and services, we expect revenue to decline the low to mid single digits against a prior year comparable that benefited from strong first-party performance, partially offset by growth in subscriptions. And hardware revenue should decline year over year."),
 it(q,"分析","Xbox","增长引擎换挡：内容服务仅+1%，Game Pass与第三方内容增长抵消第一方下滑（上季第一方是主驱动）；硬件-29%",
    "","2025-10-29",basis="10-Q 2025Q3 p16：Xbox hardware revenue decreased 29% ... Xbox content and services revenue increased 1% on a strong prior year comparable with growth in Xbox Game Pass and third-party content, offset in part by a decline in first-party content；2025Q2 Hood：driven by better-than-expected performance from first-party content and Xbox Game Pass"),
]
q = "2025Q4"
D[q] = [
 it(q,"产品数据","Xbox","Nadella：致力于让游戏覆盖Xbox、PC、云及所有设备；本季Xbox的PC玩家数和付费串流时长均创纪录",H,"2025-12",T(q),0,
    "In gaming, we are committed to delivering great games across Xbox, PC, Cloud, and every other device, and we saw record PC players and paid streaming hours on Xbox."),
 it(q,"战略指引","Game Pass","Hood指引下季内容与服务中个位数下滑（上年同期内容表现强），Game Pass增长部分抵消；硬件继续下滑（2026-01-28）",A,"2026-01-28",T(q),0,
    "And in Xbox content and services, we expect revenue to decline in the mid-single digits against a prior year comparable that benefited from strong content performance, partially offset by growth in Xbox Game Pass. And hardware revenue should decline year over year."),
 it(q,"分析","Xbox","下滑从硬件扩散到内容：内容服务-5%且低于预期，Hood归因第一方内容并波及整个平台；基数含《使命召唤：黑色行动 6》首发季；硬件-32%",
    "","2026-01-28",basis="Hood 2026-01-28：Xbox content and services revenue decreased 5% ... below expectations driven by first-party content with impact across the platform；10-Q 2025Q4 p19：Xbox hardware revenue decreased 32% ... on a prior year comparable that benefited from strong first-party content performance；2024Q4 info：黑色行动6首发季玩家数超系列任何付费作品"),
 it(q,"分析","Xbox","本季游戏业务计提减值（未披露金额与对象），推高MPC营业费用6%和集团研发费用；与第一方内容低于预期同季出现",
    "","2026-01-28",basis="10-Q 2025Q4 p19：Operating expenses increased $236 million or 6% driven by impairment charges in our Gaming business；p20：Research and development expenses increased $587 million or 7% driven by investments in compute capacity and AI talent and impairment charges in our Gaming business；Hood：below expectations driven by first-party content"),
]
for q, items in D.items():
    for x in items: print(q, len(x["text"]), x["text"])
    json.dump(items, open(f"D:/Claude-Workspace/Earnings/work/extract/microsoft/parts/info_{q}.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
