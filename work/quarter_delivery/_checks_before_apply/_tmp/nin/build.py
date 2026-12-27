import json, sys
out = sys.argv[1]
HK = "https://www.nintendo.com/hk/"
issues = [
 # ---- content issues ----
 {"ref":"info#7","kind":"basis","detail":"『两款大作叠加电影热度，抵消Switch第8年硬件下滑』：原文硬件仍同比-12.6%，并未被抵消；古川说的是大作和电影使硬件超出1500万台的初始预期（transcript p3），电影对营收和利润增长有重大影响（p5）。","fix":"王国之泪、惊奇与马力欧电影使第8年硬件达1570万台、超出1500万初始预期；电影推高IP收入并带动马力欧旧作（2024Q1_transcript p3/p5）"},
 {"ref":"info#10","kind":"text","detail":"『定档北美2026年4月3日』：原文是 'April 3, 2026 in the U.S. and many additional markets globally'，是美国及全球多数市场，不是北美。","fix":"新马力欧动画电影定档美国等多数市场2026年4月3日、日本4月24日；与Arad合作开发《塞尔达传说》真人电影（2024Q2_earnings_Nintendo_Financial_Results_2 p16）"},
 {"ref":"info#16","kind":"dup","detail":"《超级马力欧派对 空前盛会》10月发售，已在2024Q2 info#11（10月17日发售）出现过，属于同一事实跨季重复；本条的新增信息只有马力欧＆路易吉RPG（11月）和DKC Returns HD（2025年1月）。","fix":"《马力欧＆路易吉RPG 兄弟齐航！》11月、《咚奇刚 归来 HD》2025年1月发售（2024Q3_earnings_Nintendo_Six_Months p3）"},
 {"ref":"info#23","kind":"text","detail":"把计划写成了已发生：2025-02-04材料中Direct是 'scheduled to air on April 2'，体验会是 'will be held'，文中『4月2日播出专题Direct并…举办体验会』读起来像已经发生。","fix":"1月16日公布Switch 2将于2025年发售；专题Direct定于4月2日播出，并将在全球多城举办体验会（2024Q4_transcript p2）"},
 {"ref":"info#25","kind":"text","detail":"『主因是缺少…单品』言过其实：原文是 'I think one factor is that there was no single title like…'，只说是因素之一；并且古川说观望『并非完全没有影响』。","fix":"问下调指引是否因等Switch 2观望：古川称并非没有影响，但软件推迟购买影响不大，因素之一是缺少王国之泪、惊奇级单品（2024Q4_transcript p1）"},
 {"ref":"info#27","kind":"basis","detail":"『Switch 2公布引发观望，再度下调全年指引』：古川只承认观望『并非完全没有影响』，软件方面推迟购买的影响『不大』，假日季仍有大量新用户和换机/加购（transcript p1）。把观望列为下调原因之一，超出了原文。","fix":"假日季靠派对新作与捆绑销售维持，但缺乏带动全局的爆款，再度下调全年指引；常青作占第一方终端约7成（2024Q4_transcript p1/p5）"},
 {"ref":"info#60","kind":"text","detail":"涨价是2026-05-08公布的计划（'Scheduled Timing'），日本5/25、美欧9/1均在披露日之后；『升至』容易读成已生效。","fix":"Switch 2将涨价：日本5月25日起49980→59980日元，美国9月1日起449.99→499.99美元，欧洲469.99→499.99欧元（2026Q1_earnings_Nintendo_Financial_Results p11）"},
 {"ref":"info#64","kind":"basis","detail":"『增长重心转向软件与电影』原文没有依据：古川说平台业务的基本思路不变，即先扩大装机再带动软件（2026Q1_transcript p2），没有提到增长重心转向电影。另外『兼容旧作』『Pokopia拉动』有原文支持（transcript p1、Fiscal_Year p3）。","fix":"删去『增长重心转向软件与电影』，改为：成本上行（计入约1000亿日元零部件及关税成本）迫使涨价，公司仍坚持先扩装机再带软件（2026Q1_transcript p2；Financial_Results p10）"},
 {"ref":"info#71","kind":"basis","detail":"『旧作放量』言过其实：原文对Switch旧作只说 'have also shown stable sales'（1Q_Three_Months p3），是稳定，不是放量。","fix":"把『旧作放量』改为『旧作销售稳定』"},
 {"ref":"info#76","kind":"text","detail":"『影院加二次开发的盈利框架』：原文是 'generate revenues through theatrical releases and secondary initiatives'，指院线之后的二次利用（衍生、发行），译成『二次开发』含义偏了。","fix":"别府称已建立院线上映加二次利用的盈利框架，2028年及以后继续投资（2026Q3_transcript p4）"},
 {"ref":"info#79","kind":"basis","detail":"『涨价后Switch 2硬件放缓』归因不对：上半年-37.4%是相对上年首发期的高基数（公司称 'declined compared to the same period of last fiscal year'），且海外9月1日才涨价；古川称海外涨价前后差异不大（transcript p2）。『电影收入撑起利润』也不在公司给的营业利润增长原因里（只有软件占比上升和1Q IEEPA关税退款，Six_Months p3）。","fix":"Switch 2进入次年、对比首发高基数硬件下滑，但朋友收集等新作与常青软件提升软件占比，叠加1Q IEEPA关税退款推高利润；3Q起高价内存影响将加大（2026Q3 Six_Months p3；transcript p5）"},
 # ---- official Chinese title issues ----
 {"ref":"info#8","kind":"text","detail":"作品名：『路易吉洋馆2 HD』不是官方中文名。任天堂香港官方名为『路易吉洋樓２ HD』。","fix":"《路易吉洋楼2 HD》（product 字段同改）。来源：https://www.nintendo.com/hk/switch/banra/"},
 {"ref":"info#16","kind":"text","detail":"作品名：『马力欧与路易吉RPG 兄弟齐航！』与官方不一致。任天堂香港官方名为『瑪利歐＆路易吉RPG 兄弟齊航！』。","fix":"《马力欧＆路易吉RPG 兄弟齐航！》（product 字段同改）。来源：https://www.nintendo.com/hk/switch/a8e6a/"},
 {"ref":"info#39, info#42, info#49, info#67","kind":"text","detail":"作品名：『大金刚 蕉力全开』不是官方中文名。任天堂香港/台湾官方名均为『咚奇剛 蕉力全開』。","fix":"《咚奇刚 蕉力全开》（4条的 text 和 product 同改）。来源：https://www.nintendo.com/hk/games/switch2/aaaca/ ；https://www.nintendo.com/tw/games/switch2/aaaca/"},
 {"ref":"info#44, info#54","kind":"text","detail":"作品名：Kirby Air Riders 有官方中文名『卡比的馭天飛行者』（港台官网），不应保留英文原名。","fix":"《卡比的驭天飞行者》（#44 的 product 同改）。来源：https://www.nintendo.com/hk/games/switch2/aaaba/ ；https://www.nintendo.com/tw/games/switch2/aaaba/"},
 {"ref":"info#65, info#74","kind":"text","detail":"作品名：港台官方全称是『Tomodachi Life 朋友收集 夢想生活』，英文前缀是官方标题的一部分；『朋友收集 梦想生活』是省略写法。#71 basis 中的简称可以保留。","fix":"首次出现写《Tomodachi Life 朋友收集 梦想生活》（product 同改）。来源：https://www.nintendo.com/hk/switch/blfga/ ；https://www.nintendo.com/tw/switch/blfga/"},
 {"ref":"info#68","kind":"text","detail":"作品名：官方名为『Nintendo Switch Sports Resort』（港官网没有另起中文名），文中『Switch Sports Resort』是省略写法。","fix":"Nintendo Switch Sports Resort。来源：https://www.nintendo.com/hk/games/switch2/aacha/"},
 {"ref":"info#69","kind":"text","detail":"作品名：Pokémon Winds / Pokémon Waves 有官方中文名『寶可夢 風』『寶可夢 波』（《寶可夢 風與波》官方繁中网站）。","fix":"《宝可梦 风》/《宝可梦 波》（product 同改）。来源：https://www.pokemon.co.jp/ex/winds_waves/tc/"},
 {"ref":"info#73","kind":"text","detail":"作品名：Splatoon Raiders 的港官网标题为『Splatoon Raiders (斯普拉遁 塗擊隊)』，有官方中文名。","fix":"《斯普拉遁 涂击队》（Splatoon Raiders）（product 同改）。来源：https://www.nintendo.com/hk/games/switch2/aadla/"},
 {"ref":"info#75","kind":"text","detail":"作品名：Metroid Ravenous 有官方中文名。港官网发售表列『密特羅德 絕境嗜生』，Nintendo发行，2027.1.28发售，与原文『1月』一致。","fix":"《密特罗德 绝境嗜生》。来源：https://www.nintendo.com/hk/games/switch2/lineup ；https://ec.nintendo.com/HK/zh/titles/70010000135074"},
]
names_ok = {
 "马力欧赛车 世界": HK+"games/switch2/aaaaa/",
 "密特罗德 究极4 穿越未知": HK+"games/switch2/bgw5a/",
 "塞尔达传说 时之笛": HK+"games/switch2/aa9ja/",
 "星际火狐 (Star Fox)": HK+"games/switch2/abgwa/",
 "Fire Emblem: Fortune's Weave（官方即英文）": HK+"games/switch2/aacsa/",
 "Pokémon Pokopia（官方即英文）": HK+"topics",
 "宝可梦传说 Z-A": HK+"software/switch/",
 "超级马力欧派对 空前盛会": HK+"switch/a7hla/",
 "塞尔达传说 智慧的再现": HK+"switch/bdgea/",
 "纸片马力欧RPG": HK+"switch/a9qda/",
 "超级马力欧兄弟 惊奇": HK+"switch/aqmxa/",
 "塞尔达传说 王国之泪": HK+"games/switch2-edition/index.html",
 "马力欧赛车8 豪华版（港台名；国行名为马力欧卡丁车8 豪华版）": HK+"character/mario/",
 "集合啦！动物森友会": HK+"games/switch2/acbaa/",
 "斯普拉遁3": HK+"switch/av5ja/",
 "超级马力欧兄弟大电影": "https://www.nintendoswitch.com.cn/software/",
 "塞尔达传说（真人电影）": HK+"character/zelda/",
}
unverified = {
 "Xenoblade Genesis": "港台官网未查到中文名，保留英文原名（正确）",
 "超级马力欧银河大电影": "任天堂港/台/国行官网均未查到该片中文片名，与国行《超级马力欧兄弟大电影》命名一致，暂不改，待查",
}
d = {"facts_checked":0, "info_checked":80, "issues":issues,
     "name_check":{"verified_ok":names_ok, "unverified":unverified,
                   "note":"WebSearch 返回空结果，改为直接抓取任天堂香港/台湾官网作品页（title 标签）与宝可梦官方繁中站核对"}}
json.dump(d, open(out,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(issues))
