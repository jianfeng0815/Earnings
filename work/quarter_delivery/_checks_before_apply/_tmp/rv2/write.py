import json, sys
root = sys.argv[1]
nin = {
 "info_checked": 80,
 "rechecked": ["info#7","info#8","info#10","info#11","info#12","info#16","info#20","info#23","info#25","info#27","info#30","info#31","info#35","info#39","info#42","info#44","info#49","info#54","info#56","info#60","info#64","info#65","info#67","info#68","info#69","info#71","info#73","info#74","info#75","info#76","info#78","info#79"],
 "resolved": ["info#7","info#10","info#16(dup)","info#23","info#25","info#27","info#60","info#64","info#71","info#76","info#79","info#8","info#16(name)","info#39/42/49/67","info#44/54","info#65/74","info#68","info#69","info#73","info#75"],
 "unresolved": [],
 "notes": "上轮20条问题逐条回原文核对，全部解决。对比修复前后的条目，共32条被改写，含清单外的#11/#12/#20/#30/#31/#35/#56/#78，已逐条完整重核。作品名在任天堂香港官网复核了页面title：路易吉洋樓２ HD、咚奇剛 蕉力全開、卡比的馭天飛行者、Tomodachi Life 朋友收集 夢想生活、Splatoon Raiders (斯普拉遁 塗擊隊)、Nintendo Switch Sports Resort、密特羅德 絕境嗜生、兄弟齊航！！（作品页是两个！，软件列表页是一个！，取作品页正确）；宝可梦官网为寶可夢 風／寶可夢 波。#12 环球影城园区 Donkey Kong Country 的官方中文名（可能是『咚奇剛國度』）未能从 USJ 官网取到，暂按原名，未列为问题。#68/#73 分别为89和86字，超过 spec 的80字硬限，但在校验器对英文书名放宽的90字以内，沿用上轮做法。仅作提示、不列为问题：#31 的塞尔达真人电影日期2027-03-26，后在2025Q2 Financial_Results p21改为2027-05-07，info 中没有更新条；#74 的883万（累计）与#79 basis 中的881万（上半年销量）口径不同，两个数字都有出处。",
 "issues": [
  {"ref":"info#27","kind":"dup","detail":"[2024Q4 分析，本轮改写] 末句『缺少带动全局的单品为软件下调因素之一』与同季 info#25（业绩会问答：软件指引下调因素之一是缺少王国之泪、惊奇级单品）是同一事实；前半句也基本是复述古川 A1。原问题（观望归因）已解决，但改出了同季重复。上轮建议写入正文的『常青作约占第一方终端7成』只留在了 basis 里。","fix":"假日季派对新作畅销、海外同捆主机稳定但未达年初目标，再度下调全年指引；缺爆款下常青作占第一方软件终端约7成（上年约5成）（2024Q4_transcript p1/p5）"},
  {"ref":"info#79","kind":"dup","detail":"[2026Q3 分析，本轮改写] 『Switch 2硬件低于上年首发期，但朋友收集等新作与常青软件提升软件占比，叠加1Q美国IEEPA关税退款推高营业利润』与上季 info#71 的归因结构几乎一样，IEEPA退款也是1Q事件、已写在#71；末句『预计3Q起高价内存影响加大』又与同季 info#78 是同一事实。整条没有超出#71和#78的新判断。原问题（涨价归因、电影撑利润）已解决。","fix":"改写为不与#71/#78重复的上半年判断，例如：硬件同比-37.4%，但Switch 2软件+18.8%、Switch软件+6.8%，靠朋友收集881万、节奏天国289万、Splatoon Raiders 242万等新作撑住软件占比（2026Q3 Explanatory p5；Six_Months p3）；或者删除本条"},
  {"ref":"info#20","kind":"dup","detail":"[2024Q3 分析，本轮改写] 新加的首句『上年王国之泪与电影的特殊因素不再、Switch进入第8年…硬软件同比大降』与上季 info#13（上年同期王国之泪首发与马力欧电影的高基数消退…硬软件同比大降）是同一归因，没有新数字。本条的新内容是低于年初预期、下调指引和毛利率驱动，这些都有原文支持（Financial_Results p5/p8/p10，Six_Months p3）。轻微。","fix":"上半年硬软件均低于年初预期，全年硬件指引1350→1250万台、软件1.65亿→1.6亿套；数字占比升与低毛利OLED占比降推高毛利率（2024Q3 Financial_Results p5/p8）"},
  {"ref":"info#76","kind":"text","detail":"[2026Q3 战略指引，本轮改写] quote 全部是别府（Yusuke Beppu, Senior Executive Officer and Corporate Director）的原话（transcript p4），speaker 字段却只写了『古川俊太郎（社长）』，与引文不符。另外原文是 'in and beyond 2028'，即2028年及以后；『2028年后』容易读成2028年之后、不含2028年。","fix":"speaker 改为别府（按 spec 写『姓名（职务）』，职务为 Senior Executive Officer and Corporate Director），或者把 quote 换成古川 A4 的原句并把别府部分单独写明；『2028年后继续投资』改为『2028年及以后继续投资』（2026Q3_transcript p4）"},
  {"ref":"info#23","kind":"text","detail":"[2024Q4 新品管线，本轮改写] 本轮扩展后的 quote 出自古川在 A2 的回答（2024Q4_transcript p2，『Furukawa: On January 16, we announced…』），speaker 字段却为空。轻微。","fix":"speaker 填『古川俊太郎（社长）』"},
  {"ref":"info#54","kind":"text","detail":"[2025Q4 业绩会问答，本轮改写] (1)『促使日本用户更快换机』：原文是 'transition to Nintendo Switch 2 at a relatively higher rate compared to Nintendo Switch owners outside of Japan'，讲的是换机比例高于海外，不是换得更快。(2)『宝可梦Z-A』是简称，其他条目写的是《宝可梦传说 Z-A》，且原文特指 Switch 2 Edition。轻微。","fix":"问日本硬件占比超预期原因：古川称《宝可梦传说 Z-A》Switch 2版与《卡比的驭天飞行者》促使日本用户换机比例高于海外，海外略弱于预期（2025Q4_transcript p2）"},
  {"ref":"info#35","kind":"text","detail":"[2025Q1 分析，本轮改写] 正文用了英文简称『MK8D』，应写官方中文名；『IP收入降27.0%』是财务表里的同比数（Financial_Results p4、Fiscal_Year p3），放进正文属于复述财务数字。其余内容与 Fiscal_Year p3 一致。轻微。","fix":"上年王国之泪、惊奇拉动形成高基数，第9年的Switch硬软件同比回落，电影收入退坡拖累IP收入；《马力欧赛车8 豪华版》等旧作销售稳定（2025Q1_Fiscal_Year p3）"},
  {"ref":"info#11","kind":"text","detail":"[2024Q2 新品管线，清单外改写] 原文（Financial_Results_2 p14，标题 'Fiscal Year Ending March 2025'）没有『下半年』的说法，而且9月26日在任天堂财年的上半年（4-9月）里，按财年读会产生歧义。日期和作品都对。轻微。","fix":"后续阵容：《塞尔达传说 智慧的再现》定于9月26日、《超级马力欧派对 空前盛会》定于10月17日发售"},
  {"ref":"info#52","kind":"dup","detail":"[2025Q4 新品管线，未改条目，扫描中发现] 『定于4月上映』这一事实已在 info#3（2024Q1：目标2026年4月全球上映）和 info#10（2024Q2：美国4月3日、日本4月24日）出现，本条新增的只有片名。另外『配合马力欧40周年』在所引的 p20 中找不到；p21 只说电影上映前推出了银河1/2作为40周年作品，没有说电影本身是为40周年而做。","fix":"官方片名定为《超级马力欧银河大电影》（与Illumination合拍）；电影上映前推出Switch版《超级马力欧银河》1/2作为马力欧40周年作品（2025Q4_Financial_Results p20/p21）；或者删除本条"},
  {"ref":"info#14","kind":"text","detail":"[2024Q3 产品数据，未改条目，扫描中发现] 正文的『9月26日发售』在所引的 Six_Months p3 中找不到（原文只写 'released in September'），这个日期出自 2024Q2_Financial_Results_2 p14。事实本身没错。轻微。","fix":"改为『9月发售』"}
 ]
}
ten = {
 "info_checked": 82,
 "rechecked": ["info#13","info#18","info#35","info#51","info#55","info#58","info#65","info#80"],
 "resolved": ["info#31(旧)→删除","info#61(旧)→新#58","info#85(旧)→新#80","info#58(旧)→新#55","info#71(旧)→删除","info#18","info#54(旧)→新#51","info#37(旧)→删除","info#13","info#44(旧)→删除","info#69(旧)→新#65","info#36(旧)→新#35","info#63(旧)→删除"],
 "unresolved": [],
 "notes": "本轮 ref 都是删除5条后的新编号（0-81）。第二轮13个问题全部解决：5条删除，8条改写，均回原文核对。8条改写条目逐条重核，文字、数字、说话人、问题归属与原文一致，date 合理，字数在80以内。新#80的原问题基本解决，仍有一处可补，见 issues。按 spec 只扫跨季重复，以下同季轻度重叠不列为问题：#49/#50 都写了消逝的光芒买断推高海外收入；#60/#61 都写了和平流水新高；#64/#66 都讲递延收入；#69/#71/#72 都涉及Arrows。数字按季度更新的同产品条目不算重复，包括三角洲DAU、无畏契约PC/手游的季度新高、皇室战争、洛克王国。空话扫描：#11『留存良好』、#19『留存良好』出自原文且同句有具体事实，#23 结尾『埋下伏笔』略虚，均未列为问题。",
 "issues": [
  {"ref":"info#80","kind":"quality","detail":"[2026Q3 业绩会问答，第二轮改写] 原问题（漏了回答核心）基本解决，已补入『多人长青游戏开发运营比超休闲高几个数量级』。但回答的结论『AI目前只能加速前期制作等环节，还无法接管主流开发或运营』仍未写入，读者只能自己推出『不构成威胁』。轻微。","fix":"……其开发运营难度高几个数量级，AI暂只能加速前期制作（约76字；2026Q3_transcript p0）"},
  {"ref":"info#36","kind":"dup","detail":"[2025Q1 业绩会问答] 『和平精英用量增长主要来自撤离模式』与 info#9（2024Q2：引入撤离模式后和平7月DAU恢复增长）、info#12（2024Q2：向和平注入撤离等新模式）是同一事实，本条没有新数字；下季 info#39 又给了更新数字（+30%）。本条新增的内容是：射击每隔几年出现新玩法（大逃杀、撤离），扩大整体用户多于互相蚕食；三角洲高留存用户多玩撤离模式。轻微。","fix":"问多款射击能否都长青？米歇尔：射击每隔几年出现大逃杀、撤离等新玩法，扩大整体用户多于蚕食；三角洲高留存用户多玩撤离模式（2025Q1_transcript p0）"},
  {"ref":"info#15","kind":"dup","detail":"[2024Q2 分析] 末句『王者、和平错峰售卖高价道具后流水同比回升』，其原因与 info#6（2024Q1 分析：把高价值道具分散全年售卖）相同，结果与 info#2（2024Q1：3月流水恢复同比增长）基本相同，和平部分又与同季 info#9（Q2流水双位数增长）重叠。本条真正的新判断是前半句：无畏契约对增长的贡献几乎与DNF相当（2024Q2_transcript p0；公告p6）。轻微。","fix":"本土收入转正并非只靠DNF手游：米歇尔称无畏契约国服对同比增长的贡献几乎与DNF相当；本土流水增速快于收入，递延为后续季度储备增量（2024Q2_earnings p6；transcript p0）"},
  {"ref":"info#52","kind":"basis","detail":"[2025Q3 分析] 『本土增长靠新品放量与IP扩端』漏掉了公告p6明列的第三个驱动：《王者荣耀》《和平精英》等长青游戏的收入增长。basis 里写了这一点，正文却没有体现，属于上轮旧#63（增长引擎已换为射击新品）那一类过度归因。其余内容是同季 info#46/#47/#48 事实的复述。","fix":"本土增长新老并进：三角洲（9月DAU超3000万）与无畏契约扩至移动端（合并MAU翻倍）贡献新增量，王者、和平等长青亦增长（2025Q3_earnings p6；transcript p0）；或者按『分析条复述事实即删』删除"},
  {"ref":"info#37","kind":"basis","detail":"[2025Q1 分析] 『本土增长由射击品类整体扩张驱动』用的是米歇尔的说法（'that's what underpinned our domestic game revenue growth'），但公告与CFO的口径是王者与和平增长，加上DNF起源与三角洲的贡献（2025Q1_presentation p2；transcript p0）；王者（MOBA）和DNF都不是射击游戏，正文没有体现。轻微。","fix":"本土增长来自射击品类整体扩张（和平撤离模式、三角洲、无畏契约、CF手游），叠加王者增长、DNF贡献与去年同期低基数"},
  {"ref":"info#73","kind":"quality","detail":"[2026Q2 分析] 全句只是复述公告p6（同比驱动）和p10（环比驱动）列出的游戏名单，没有说明因果，也没有和前几季比较，正是第二轮删除旧#63/#71时用的『分析条复述事实』那一类。同季 info#67/#68 已有三角洲、无畏契约、洛克王国的数据。","fix":"删除；或改写为有判断的一句，例如说明本土同比+17%中新游（三角洲、源能行动、洛克王国）与老游戏的贡献结构较上季有何变化，须有原文支持"}
 ]
}
json.dump(nin, open(root+'/work/checks/nintendo_reverify_info.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(ten, open(root+'/work/checks/tencent_reverify2_info.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
