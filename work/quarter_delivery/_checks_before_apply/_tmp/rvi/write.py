import json
ne = {"facts_checked": 0, "info_checked": 86, "resolved": 29, "unresolved": [],
 "scope_note": "原29条问题全部回原文复核；被改写的29处(28条)按verify_spec重核；86条全量做跨季重复与空话/复述财务扫描。",
 "issues": [
  {"ref": "info#55", "kind": "basis",
   "detail": "（修复连带问题）basis仍写“丁磊称聚焦已成功产品”，但#52已确认答者是胡志鹏（2025Q3_transcript p0 “Drew Peng Hu: I will answer this question”），修复没有同步过来。另外正文“Q3增长主要来自存量产品改造而非新品”与管理层同比归因冲突：原文是“FWJ Online, Aggie Party, and newly launched Where Wings Meet and Marvel Rivals, as well as certain licensed games”，燕云和漫威争锋被明确列为新品驱动",
   "fix": "basis改为“胡志鹏称聚焦已成功产品”；正文删去“而非新品”，按管理层口径写梦幻端游、蛋仔＋燕云、漫威争锋（2025Q3_transcript p0）"},
  {"ref": "info#31", "kind": "basis",
   "detail": "（范围外新发现，同#7/#15/#47一类）“全年增量主要来自梦幻手游、大话2、第五人格等长青产品创纪录及暴雪回归”找不到原文依据：创纪录不等于贡献了增量。管理层只给了Q4口径：“The Q4 growth was primarily driven by titles such as Naraka Bladepoint, Westworld Journey Online 2, and several licensed titles”（指PC端）；新闻稿p1写的是部分手游收入减少，被PC游戏（含代理）抵消",
   "fix": "依据2024Q4_transcript p0改写为Q4 PC增长来自永劫、大话2端游和代理产品，再加漫威、燕云12月上线贡献时间短；删掉“全年增量主要来自……”"},
  {"ref": "info#77", "kind": "basis",
   "detail": "（范围外新发现）管理层对2026Q2的同比归因是“higher net revenue from self-development games, such as [Fantasy Westward Journey] Franchise, and [Where Winds Meet]”，环比下降则是因为部分自研和代理游戏收入小幅下降。正文把蛋仔、逆水寒列为增长支撑，管理层并未点名，主要驱动的梦幻系反而没写",
   "fix": "依据2026Q2_transcript p0改为“同比增长来自梦幻西游系列和燕云（管理层口径）”，蛋仔、逆水寒只作活跃度补充"},
  {"ref": "info#2", "kind": "quality",
   "detail": "（轻微）后半句“持续加码UGC生态”没有具体对象和数字，属于空话",
   "fix": "删掉后半句，或改为原文的具体动作（2024Q1_transcript p0：推出编程学习App“Learn Programming with Aggie Party”）"}
 ]}
s7 = {"facts_checked": 0, "info_checked": 48, "resolved": 14,
 "unresolved": [{"orig_ref": "info#16", "now": "info#13",
   "text": "重点储备：日式Q版MMO《代号MLK》，写实三国SLG《代号正奇SLG》、美式卡通生存SLG《代号XSSLG》等",
   "why": "猎魂世界的重复已删掉，但修复说明称这三款是“本期新出现”，与原文不符：《代号MLK》《代号正奇SLG》在2024半年报p14储备表里已列出"}],
 "scope_note": "8条删除已按text确认不在文件中（回购、分红合计、注销、P&C前二十、寻道联动等均无残留）；7条改写已回原文重核；48条全量做跨季重复与空话扫描；另核了全部quote的页码。",
 "issues": [
  {"ref": "info#13（原#16）", "kind": "dup",
   "detail": "《代号MLK》《代号正奇SLG》已出现在2024Q2半年报p14“公司部分重要储备产品”表中（自研 代号MLK 日式Q版MMORPG；自研 代号正奇SLG 写实三国SLG），不是年报新增。年报p16新增的只有《代号XSSLG》《代号GMSLG》《失落之门：序章》。另外，储备清单本身没有时间点，价值偏低",
   "fix": "改为“年报新增储备《失落之门：序章》（西方魔幻MMO）、《代号XSSLG》、《代号GMSLG》”（2024Q4年报p16），或整条删除"},
  {"ref": "info#15（原#19）", "kind": "basis",
   "detail": "原问题（寻道大千不是新品、小游戏无依据）已解决，但改写后的basis有新错误：引用的“年报p27：预付款项因《灵魂序章》等新游上线预付流量费增加”方向读反了。原文是2024年末预付款项7.30亿，比上年末11.43亿下降，这句话解释的是上年末余额高（《灵魂序章》是2023年末上线）。另外全年收入归因借用的是半年报p17的H1口径，年报p24销售费用+6.84%没有给出原因",
   "fix": "删掉p27那句；正文或basis注明“H1口径（2024半年报p17）”"},
  {"ref": "info#32", "kind": "quality",
   "detail": "（一致性）分红事项被标成“战略指引”。修复轮已经按同一标准删除了#9（中期分红规划）、#18和#36（全年分红合计），本条留下与之不一致。其中“2025年度拟每10股派4.0元”是例行分红；只有“中期分红上限从每期5亿改为不超过当期归母净利”算政策变化（与2024Q4年报p77、2025Q2 p49、2025Q4 p74的5亿上限对比可确认），但它也不是“方向判断+理由”",
   "fix": "删除；如要保留，只留上限口径变化，并确认type归属（2026Q1季报p4）"},
  {"ref": "info#0,2,3,4,5,6,7,11,12,13,14,16,18,19,20,24,25,26,27,28,29,31,32,35,36,37,38,39,40,43,44,45", "kind": "text",
   "detail": "三七全部32条带quote的info，page都比实际页小1：quote完整出现在page+1页，在所标页里找不到（例：#24标p11，原文在2025Q4年报PAGE 12；#0标p1，原文在2024Q1季报PAGE 2）。校验器允许quote跨到下一页，所以没有报错。facts的406条页码全部正确，只有info有偏移。修复轮引用的页码（如“2025年报p13”）与条目自身的page也不一致",
   "fix": "32条的page全部+1（网易86条页码无此问题）"}
 ]}
for slug, d in (("netease", ne), ("37", s7)):
    json.dump(d, open(f"work/checks/{slug}_reverify_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
