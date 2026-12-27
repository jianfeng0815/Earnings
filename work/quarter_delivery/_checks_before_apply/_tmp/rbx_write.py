import json,sys
sys.stdout.reconfigure(encoding="utf-8")
I=[
("info#4","text","说话人混拼：“全年bookings指引下调约4%”出自股东信p6与Guthrie（CFO）的回答（\"top line guide number is down by about 4%\"）；Baszucki只说“lowering our guidance in 2024 a bit. Mike will highlight that”。归因（低端安卓拖累、新内容曝光不足）确为Baszucki所说。","改为“Baszucki：低端安卓性能拖累与新内容曝光不足致Q1不及预期，已改搜索推荐；全年bookings指引下调约4%（信p6）”或拆开标注说话人"),
("info#5","text","“仅作广告归因”过度：原文“partially because it's a way for our partners to attribute and measure ... in addition to buy stuff”，归因只是理由之一。","改为“实体购物不计入2024-25年模型，部分用途是帮品牌做广告归因”（2024Q1_transcript p0）"),
("info#11","dup","“视频广告产品上线”与2024Q1 info#3“5月1日视频广告向全部广告主自助开放”是同一事件（5月1日宣布并上线），数字/状态无新增。","删去“视频广告产品上线”，只留e.l.f. Beauty购物测试（2024Q2_presentation p1）"),
("info#13","dup","“品牌广告/购物只是增量、核心业务即可达成20%+”与2024Q1 info#6（广告2025年起指引、2026-27年才显著贡献、核心20%增长仍成立）是同一管理层表态，无新事实。","删除，或换成本季新信息（如Guthrie称下半年指引上调约8500万美元的来源）"),
("info#21","dup","“2025年20%增长靠核心游戏业务即可、不依赖广告”与info#6、#13第三次重复同一表态；只有“非主机+28%”是本季新数字，但该数字已在info#17。","删除，或改写成本季独有内容"),
("info#15","text","“美加增速最高”含义走样：原文是美加DAU增速为“2021Q1以来最高”（highest rate since Q1 2021），不是各地区中最高。basis写对了，text写错了。","改为“美加DAU增速创2021Q1以来最高”（2024Q2_presentation p1）"),
("info#23","text","体验名Rivals未加书名号。","改为《Rivals》"),
("info#25","quality","“2024年DevEx分成超9.22亿美元”就是10-K损益表的Developer exchange fees全年数（922,821千美元，10-K p20/p22），属于复述财务表数字。","删除；如保留开发者生态，可换成本季逐字稿里非报表的数据"),
("info#27","text","时间错配：原文只说3D基础模型“将在Studio中提供”，没给季度；“in Q2”指的是体验内3D生成。text写成“Q2推出3D基础模型”。","改为“Q1上线体验内文本生成；推出3D基础模型，Q2扩展到体验内3D生成”（2024Q4_transcript p0）"),
("info#28","text","“降低开发者成本”理解有误：Robux发放与实际到手现金挂钩（差异化定价），降低的是Roblox的支付渠道成本（COGS），从而有更多钱流向开发者。原文\"drives their cogs down\"转写含糊，结合上下文（COGS as a percent of bookings）指平台成本。","改为“Robux发放与实收现金挂钩，压低支付渠道成本，更多钱流向开发者，DevEx占Bookings比例将缓慢上升”"),
("info#29","text","“因Q3基数最高”不准确：原文是2024Q3 bookings同比+34%这个“增速”很高（lapping very strong results），而不是Q3绝对额最高（Q4 2024 bookings更高）。","改为“因需跨越2024Q3同比+34%的高增长”（2024Q4_presentation p1）"),
("info#32","text","Bookings与消费混用：Bookings是公司层面指标，体验层面的口径是体验内消费。股东信p1写的是\"spending among experiences ranked 11-50 more than doubled\"，逐字稿只说\"growing\"。text写成“体验Bookings”。","改为“第11-50名体验的消费同比翻倍以上（上年同期约+5%）”（2025Q1_presentation p1）"),
("info#34","dup","同季重复：“第100名创作者也超100万美元”与info#32后半句“超100位开发者近12月收入逾百万美元”是同一事实。","#34删去后半句，或#32删去后半句"),
("info#36","text","text夹英文“older users”，规则要求中文写。另外原文说的是这些品类在行业中（不在Roblox上）通常变现更高。","改为“这些品类在业内年长用户中的变现通常高于Roblox”"),
("info#40","text","体验名未加书名号：Grow a Garden、Steal a Brainrot、Ink Game。","改为《Grow a Garden》《Steal a Brainrot》《Ink Game》"),
("info#41","text","体验名Grow a Garden未加书名号。另外同季股东信p1已给出更精确的数：7月峰值近2200万、平台历史峰值超3200万，逐字稿只说“超2000万/超3000万”。","改为《Grow a Garden》，数字建议用信p1：7月同时在线近2200万（创世界纪录），平台峰值超3200万"),
("info#42","text","漏了“超”：原文Korea \"over 120%\"、Indonesia \"over 150%\"，text写成“+120%”“+150%”。","改为“韩国超+120%、印尼超+150%”"),
("info#44","text","说话人混拼：“激励视频与Google整合进入beta”是Baszucki开场白说的，“近100家发行方接入”才是Chopra说的；speaker只标了Chopra。","拆开标注，或改为“Baszucki：…进入beta；Chopra：近100家发行方已接入”"),
("info#46","text","《Grow a Garden》未加书名号。另外“好友同玩时长1.5-2倍”是平台整体数据（共玩用户对比非共玩用户），不是Grow a Garden自己的数据，text容易读成该游戏的数据。","改为“…社交属性强（平台上共玩用户互动是非共玩的1.5-2倍）…”，并加书名号"),
("info#47","text","Grow a Garden未加书名号。","改为《Grow a Garden》"),
("info#48","dup","季度归属/重复：“Grow a Garden 7月同时在线近2200万”已在2025Q2股东信p1披露（\"surpassed in July with nearly 22 million concurrent users\"），本季只是复述。另外体验名未加书名号；Steal a Brainrot“9月”与本季信中\"Earlier this month\"（信件日期10月30日）不一致，2025Q4信写的是2025年9月。","#48只留《Steal a Brainrot》破2500万（月份标注依据2025Q4信），2200万放到2025Q2的info#41"),
("info#61","text","Grow a Garden未加书名号。","改为“《Grow a Garden》级爆款”"),
("info#69","text","“为拉动18岁以上用户”不在引用页（股东信p1只说按用户群定制）。这个理由出自同季逐字稿Baszucki（\"especially to grow our 18 and up user base\"），可以写，但来源要对上。","把出处改为2026Q1_transcript p0（Baszucki），或删去这半句"),
("info#74","text","体验名未加书名号：Animal Hospital、Grow a Garden 2、Kick a Lucky Block。","改为《Animal Hospital》《Grow a Garden 2》《Kick a Lucky Block》"),
("info#77","text","说话人：quote和file都是2026Q2股东信，不是Baszucki的发言；text却写“Baszucki：”。逐字稿里Baszucki讲过80%/2000亿美元和2D，但条目引用的是信。","speaker留空、去掉“Baszucki：”，或改引逐字稿相应段落"),
("info#80","quality","含排名/榜单信息：“Q3进入同时在线前20”是排名/名次类信息（第6条）。另外体验名Steal an Egg、Huss Valley未加书名号；这段是Baszucki开场白，speaker却为空。","删去“进入同时在线前20”，改为“两款近乎全AI创作的《Steal an Egg》《Huss Valley》在Q3跻身热门”，并补speaker=David Baszucki（联合创始人兼CEO）"),
("info#66,#81,#83,#84","text","说话人缺失：这几条都出自逐字稿Baszucki的开场白，speaker为空（规则要求写“姓名（职务）”）。#84还漏了“超”：原文\"over 500,000 users\"。","speaker补David Baszucki（联合创始人兼CEO）；#84改为“超50万用户”"),
("info#87","quality","分析条基本在复述Data Sheet数字（DAU环比+15M、欧洲/其他各+6M、美加ABPDAU-4%），因果很浅：用上季逐字稿的“俄罗斯复网+季节性”来对数，却没用本季原文给出的驱动因素——Chopra称Q3 bookings超指引上限，主要靠留存和互动，经季节调整的留存为2021年来最高，RFY推荐带动新作迅速起量，但美国年轻用户变现仍受压。ABPDAU-4%也没和结论连起来。","改为“Q3 bookings超指引靠留存：RFY推荐使季调留存创2021年来新高、新作快速起量，DAU环比+12%；但美国年轻用户变现仍弱，美加ABPDAU同比-4%”（2026Q3_transcript p4/p6，DS p4）"),
]
issues=[{"ref":r,"kind":k,"detail":d,"fix":f} for r,k,d,f in I]
qn={
 "summary":"信息量好：88条里绝大多数都有具体数字、名称和时间，逐条回原文核对，没有发现编造或抄错的数字，DAU/同时在线/bookings/消费等口径基本对（只有#32把体验消费写成Bookings）。取舍大体抓住了每季主线：2024Q1下调指引与反弹、2024Q3主机基数、2025Q2-Q3《Grow a Garden》《Steal a Brainrot》爆发与东南亚区域定价、2025Q4起年龄校验与18+用户、2026Q1-Q2下调指引和推荐算法转向、2026Q3 AI创作与Build。主要短板：(1) 书名号规则几乎全部没执行（约10条漏《》）；(2) 2024年的产品数据名额被“13岁以上DAU增速”和“品牌合作累计数”这类平台人口统计反复占用（#0/#8/#16/#24、#2/#10），具体体验的数据偏少；(3) 同一管理层表态跨季重复（#6/#13/#21），同季内也有冗余（#32/#34、#76/#79）；(4) 说话人纪律一般：有混拼（#4、#44），信件内容挂到CEO名下（#77），逐字稿条目speaker为空。因果深度：分析条大多把管理层自己的归因转述得准确、简洁（#7、#15、#23、#31、#55、#63、#71、#79），比好样例更偏“复述管理层解释”，自己做的跨季串联不多；最后一季的分析（#87）明显偏弱。和spec好样例比，数字密度相当，取舍和格式纪律略逊。总体结论：可以作为主力抽取模型，但必须保留独立核验；建议在提示里加强书名号、说话人、跨季去重三条硬规则。",
 "best":[
  {"ref":"info#55","why":"2025Q3分析：用“付费+88%快于DAU+70%”这个数字反差，串起“6月区域定价→东南亚付费渗透↑→地区结构拉低人均”，因果完整，全部有本季原文支持，正是spec要的“把事实串起来解释”。"},
  {"ref":"info#33","why":"2025Q1：目标品类（RPG、体育竞速、射击）Robux消费+69%、占比17%→20%，是公司自己披露、不在财务表里、能直接检验“品类扩张”战略的产品数据，信息密度高。"}
 ],
 "weakest":[
  {"ref":"info#87","why":"2026Q3分析：主要复述Data Sheet的地区DAU数字，用上季的俄罗斯复网预期来对账，没用本季的真实驱动（留存创2021年来新高、推荐带新作、bookings超指引），ABPDAU-4%也没和结论连起来。"},
  {"ref":"info#2","why":"2024Q1：“累计品牌合作体验超370个”信息价值低，下季#10又用“超400个”占一个产品数据名额；同季更有价值的Q1不及预期细节（Hunt活动、动态价格下限效果）反而没有单独成条。"}
 ]
}
out={"facts_checked":0,"info_checked":88,"ref_base":"info#N = info.json items 数组的 0 起下标","issues":issues,"quality_notes":qn}
json.dump(out,open("D:/Claude-Workspace/Earnings/work/checks/roblox_verify_info.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
from collections import Counter
print(len(issues),Counter(i["kind"] for i in issues))
