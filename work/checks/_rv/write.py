import json,sys
sys.stdout.reconfigure(encoding="utf-8")
def items(s): return json.load(open(f"work/extract/{s}/info.json",encoding="utf-8"))["items"]
def T(s,i): return items(s)[i]["text"]
out={}
out["sony"]={"resolved":15,"unresolved":[],
 "scope_note":"15条原问题逐条按text回原文确认：作品名5条（档案已改《羊蹄山之魂》，全文统一）+2条（《HELLDIVERS™ 绝地潜兵2》《Ghost of Tsushima》）；3条删除（Metacritic两条、空话一条）无残留；#30/#35/#76/#27/#72改写均回原文重核数字、说话人与因果。82条全量做跨季重复与榜单/评分扫描。",
 "issues":[
  {"ref":"info#30","kind":"text","detail":"2024Q4分析条“上年同期有蜘蛛侠2高基数”作品名未加《》，档案名为Marvel's Spider-Man 2（Steam国区无中文名）。原文2024Q4_presentation p7：'we had the big hit of Marvelʼs Spider-Man 2 in the same quarter of the previous fiscal year'","fix":"改为“上年同期有《Marvel's Spider-Man 2》高基数，……”"},
  {"ref":"info#26","kind":"text","detail":"《死亡搁浅》（前作Death Stranding）未在registry/profiles/sony.md §3登记，档案只有Death Stranding 2: On the Beach→死亡搁浅2","fix":"查证官方中文名后登记档案；或删去“《死亡搁浅》续作”，只写“FY25计划推出《死亡搁浅2》”（2024Q4_presentation p10）"},
  {"ref":"info#55","kind":"dup","detail":"“下财年将推出《漫威金刚狼》”已在2025Q3 info#48（下财年上行来自《漫威金刚狼》）出现，本条新增的只有《失落星船：马拉松》3月5日与《SAROS》。轻微","fix":"改为“《失落星船：马拉松》定于3月5日发售，称Bungie已强化游戏体验；下财年还将推出《SAROS》等新作”（2025Q4_presentation p9）"}
 ]}
out["microsoft"]={"resolved":19,"unresolved":[],
 "scope_note":"19条原问题全部回原文确认：删除2条（原#9、#48）无残留；排名删除3条（PC Game Pass、我的世界票房、top publisher）text已无排名；7条分析/basis改写逐句在10-Q/10-K/逐字稿找到原文（含#40 R&D +$587m、#45 COGS -$584m、#53 opex -3% driven by XBOX）。54条全量跨季扫描：Hood各季指引数字不同、产品纪录各季口径不同，不算重复；无榜单/第三方评分。",
 "issues":[]}
out["ea"]={"resolved":32,
 "unresolved":[{"orig_ref":"info#29","now":"info#29","text":T("ea",29),"why":"原问题要求FC加《》；第一处已改《EA SPORTS FC》，后半句“FC低于预期约一半……”仍未加《》"}],
 "scope_note":"33条原问题逐条回原文：31条加《》/改写已核；#4/#5/#63口径改写与10-K p16-17逐项一致；#61新闻稿口径已分开；#42驳回成立（档案现为“战地风云6”无空格）。67条全量跨季与榜单扫描。",
 "issues":[
  {"ref":"info#29","kind":"text","detail":"“其余为竞技玩家流失”与原文不符：Wilson说'Softer than expected engagement made up most of the rest'，竞技玩家群体是'lower than expected engagement'，不是流失；且“FC低于预期”未加《》","fix":"改为“……；《EA SPORTS FC 25》低于预期约一半因新玩家获取慢，其余主要是竞技玩家参与度低于预期”（2024Q4_transcript p0）"},
  {"ref":"info#21","kind":"text","detail":"“两款美式橄榄球作品的Ultimate Team及FC内购”中FC未加《》（指global football/EA SPORTS FC Ultimate Team）","fix":"改为“……及《EA SPORTS FC》UT内购”（2024Q3 10-Q p19）"},
  {"ref":"info#49","kind":"quarter","detail":"修复时新加的“本季相继上线”不对：本条q=2025Q3（7-9月），date=2025-10；当季10-Q p19只写'pre-release activities for Battlefield 6 and skate.'（上市前营销），2025Q2逐字稿提到《战地风云6》10月10日发售，即季末之后","fix":"删去“本季”：“《skate.》与《战地风云6》相继上线，公司称首发成功”（2025Q3_ea_PressRelease p1）"},
  {"ref":"info#0","kind":"text","detail":"括注“约15–19%”是添加的解释，原文只有'high-teens percent'；15%通常算mid-teens，括注范围本身不准","fix":"删去括注，写“增长high-teens%（高十几个百分点）”或直接保留原文high-teens"},
  {"ref":"info#64","kind":"text","detail":"“与FC全游戏销售增长”中FC未加《》（原文'sales in EA SPORTS FC'）","fix":"改为“与《EA SPORTS FC》全游戏销售增长一起……”（2026Q2 10-Q p14）"}
 ]}
out["taketwo"]={"resolved":29,"unresolved":[],
 "scope_note":"29条原问题（含#7、#27、#28各两项）逐条回原文：2024年各季作品名全部已加《》且与档案一致（Star Wars: Hunters、Game of Thrones: Legends已登记）；#82 Netflix排名已删；#84改为预测口径（演示稿p8 NO CHANGE）；#62/#28/#27/#41/#7改写已核。87条全量跨季扫描：GTA V/RDR2累计出货、RCS指引、NBA 2K各代数据均为数字更新，不算重复。",
 "issues":[
  {"ref":"info#31","kind":"text","detail":"“《NBA 2K25》RCS+30%”与原文不符：CFO原话'NBA 2K grew over 30%'，应为“增超30%”；同季info#24也写“RCS同比增超30%”","fix":"改为“《NBA 2K》RCS增超30%抵消手游放缓；……”（2024Q4_transcript p0）"},
  {"ref":"info#4","kind":"text","detail":"“Gearbox（无主之地开发商）”中作品名未加《》，档案系列名为“无主之地”","fix":"改为“Gearbox（《无主之地》开发商）”"},
  {"ref":"info#35","kind":"text","detail":"“带动文明系列FY25净收入”中系列名未加《》（原文Sid Meier's Civilization franchise）","fix":"改为“带动《席德·梅尔的文明》系列FY25净收入同比增1.272亿美元”（2025Q1 10-K p21）"},
  {"ref":"info#19","kind":"dup","detail":"“FY26将推《Grand Theft Auto VI》”与2024Q1 info#3（发售窗口收窄至2025年秋季）是同一事实；本条新增的是《文明VII》2月11日及《无主之地4》《四海兄弟：故乡》进FY26。轻微","fix":"改为“《席德·梅尔的文明VII》定2025年2月11日发售；《无主之地4》《四海兄弟：故乡》将与GTA VI同在FY26推出”或删去GTA VI部分"}
 ]}
out["roblox"]={"resolved":31,"unresolved":[],
 "scope_note":"31条原问题（含#66/#81/#83/#84合并项）逐条回原文：3条删除（原#13、#21、#25）无残留；书名号、说话人、数字（超+120%/超+150%、超50万、近2200万）均已改对；#87改写的留存、DAU环比+12%、美加ABPDAU -4%在逐字稿p4/p6与Data Sheet p4核实。85条全量跨季与榜单扫描。",
 "issues":[
  {"ref":"info#45","kind":"text","detail":"“2025年9月”不在本条quote所在页：2025Q3股东信（10月30日）写'Earlier this month, Steal a Brainrot eclipsed 25 million'，按信件日期是10月；“9月”出自下一季2025Q4股东信。两份公司材料说法不一，本条月份没有本页原文支持","fix":"去掉月份：“《Steal a Brainrot》同时在线破2500万”（2025Q3_presentation p1），date按信件写2025-10；或注明“2025Q4股东信称9月”"},
  {"ref":"info#77","kind":"basis","detail":"把两款近乎全AI创作的作品认定为《Steal an Egg》《Huss Valley》，依据不足：p3只说'2 titles created almost exclusively with AI hit the top 20'未点名；p4开头'That's Break and Steal an Egg and Huss Valley'是断句不全的转写（似列了三个名字）；Chopra p6只说推荐算法帮这两款快速起量，没说是AI创作","fix":"去掉作品名：“前100名体验80%以上用AI创作；两款近乎全AI创作的游戏在Q3跻身热门”（2026Q3_transcript p3）"},
  {"ref":"info#84","kind":"basis","detail":"basis写“138M DAU同比+12%”，原文是'138 million DAUs in Q3, up 12% quarter-on-quarter'（逐字稿p4），应为环比；text写环比是对的","fix":"basis改为“138M DAU环比+12%”"}
 ]}
for s,d in out.items():
    json.dump(d,open(f"work/checks/{s}_reverify_info.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(s,d["resolved"],len(d["unresolved"]),len(d["issues"]))
