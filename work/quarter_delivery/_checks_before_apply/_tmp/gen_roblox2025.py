import json, pathlib
OUT = pathlib.Path(r"D:/Claude-Workspace/Earnings/work/extract/roblox/parts")
DB = "David Baszucki（联合创始人兼CEO）"; MG = "Mike Guthrie（CFO）"; NC = "Naveen Chopra（CFO）"
def it(q, typ, prod, text, sp, date, kind, quote, page=0):
    f = {"Q":"transcript","L":"presentation"}[kind]
    fn = f"{q}_{f}_Roblox_{'Transcript' if kind=='Q' else 'Presentation'}.txt"
    return {"q":q,"type":typ,"product":prod,"text":text,"speaker":sp,"date":date,"file":fn,"page":0 if kind=='Q' else 1,"quote":quote}
def an(q, text, date, basis): return {"q":q,"type":"分析","product":"Roblox","text":text,"speaker":"","date":date,"basis":basis}
data = {}
q="2025Q1"
data[q] = [
 it(q,"产品数据","Roblox","第11-50名体验Bookings同比增超100%（上年同期约5%）；超100位开发者近12月收入逾百万美元",MG,"2025-05","Q",
    "experiences numbered 11 to 50 on our platform, a year ago they were growing at about 5%. And this year, year over year, they're growing at over 100%. So that means more developers in the platform and, frankly, more genres, which is very important as we strive to get 10% of the gaming market. And a great data point is that just over 100 developers over the last 12 months have earned more than $1 million."),
 it(q,"产品数据","Roblox","RPG、体育竞速、射击三大目标品类Robux消费同比+69%，占总消费份额由17%升至20%",
    "","2025-05","L","Robux spending in these target genres grew 69% from Q1 2024 to Q1 2025, and accounted for over a quarter of the year-over-year Robux spending growth in Q1 2025. As a result, the share of total Robux spending for these genres grew from 17% in Q1 2024 to 20% in Q1 2025."),
 it(q,"产品数据","Roblox","近12个月前100名创作者人均收入670万美元（+35%），第100名也超100万美元",DB,"2025-05","Q",
    "Our top 100 creators now earned $6.7 million on average in the last 12 months. That's up 35% versus the 12-month period ended March 31, 2024. And the top 100 creators earned over a million in the last 12 months."),
 it(q,"新品管线","Roblox","4月宣布与Google Ad Manager合作，推广激励视频等沉浸式广告格式，整合进行中","","2025-04","L",
    "In April, we announced a partnership with Google Ad Manager to help scale immersive ad formats like our new Rewarded Video ads."),
 it(q,"战略指引","Roblox","Baszucki：先抓品类扩张与DAU/时长增长，不急于抬高每小时Bookings；目标品类older users变现通常更高",DB,"2025-05","Q",
    "we always first go back to growth rather than increasing bookings per hour. And we think there's enormous opportunity for DAU and hourly growth. Some of this I believe will come naturally as we analyze many of the genres on our platform. Irrespective of how we are monetizing the genres I mentioned, RPG, sports and racing and battle, typically amongst older users, I think as people would look at bookings per DAU or bookings per hour, and don't hold me to this, do your own research, I think you would find those typically monetized even higher than we monetize."),
 it(q,"业绩会问答","Roblox","问：宏观走弱是否冲击；Baszucki：多数用户不付费、付费属小额，2007-08年下行期影响极小",DB,"2025-05","Q",
    "we were alive and we saw minimal impact. during that. From a high level, Roblox is something where the majority of the people on our platform don't spend money. And then for others, these are small incremental amounts."),
 it(q,"业绩会问答","Roblox","问：Shopify与电商的战略地位；Baszucki：达成10%游戏市场约需3亿DAU，目标10亿，实物购物是延伸",DB,"2025-05","Q",
    "we roughly estimate that could be around 300 million daily actives. Our goal is a billion. And as we go to a billion, we do believe in addition to the physical shopping that we do, the 2D shopping we do by ourselves, the fun that we've seen in a lot of fashion and clothing oriented experiences on the platform, We'll continue to expand to the purchase of physical items as part of that."),
 an(q,"增长由头部转向腰部与目标品类：11-50名体验增速5%→100%+，品类份额17%→20%，美加ABPDAU创2021年来最高增速","2025-05",
    "逐字稿Guthrie：11-50名体验增速约5%→100%+；信件p1：目标品类消费份额17%→20%；信件p1：美加ABPDAU+7%为2021年来最高；定价优化中位创作者收入+4%"),
]
q="2025Q2"
data[q] = [
 it(q,"产品数据","Roblox","7月5款体验DAU超1000万，含Grow a Garden、Steal a Brainrot、Ink Game，其中4款为近一年新作",DB,"2025-07","Q",
    "we currently have five experiences with over 10 million daily active users, including hits such as Grow a Garden, Steal a Brain Rot, Brookhaven, 99 Nights in the Forest and Ink Game. Four out of five of these experiences have been launched in the last 12 months."),
 it(q,"产品数据","Grow a Garden","Grow a Garden同时在线破2000万、平台峰值超3000万；此前吉尼斯纪录约1400-1500万",DB,"2025-07","Q",
    "we are pushing numbers above 30 million concurrent players at the same time and grow a garden in the past few weeks has gone over 20 million concurrence. Prior to that, I believe in the Guinness Book of World Records, the peak concurrent of any game was in the 14 to 15 million."),
 it(q,"产品数据","Roblox","Q2 Bookings同比：菲律宾约+100%、韩国+120%、印尼+150%；亚太整体+75%",DB,"2025-07","Q",
    "APAC grew 75% driven by strength in strategic markets across the region. Here's some notable call outs on year on year Q2 bookings growth. Japan over 50% India over 90% Philippines approximately 100% Korea over 120% Indonesia over 150% year on year."),
 it(q,"新品管线","Roblox","7月上线Creator Rewards：新用户或回流用户的Robux购买收入，限期向创作者分成35%","","2025-07","L",
    "an Audience Expansion Reward that shares 35% of Robux purchase revenue from new or reactivated users"),
 it(q,"新品管线","Roblox","激励视频与Google整合进入beta，已有近100家发行方接入",NC,"2025-07","Q",
    "I think we have almost 100 publishers now onboarded."),
 it(q,"战略指引","Roblox","Chopra：Q3指引假设爆款增速向基础趋势回落，8-9月同比基数更高，Q4再留余量",NC,"2025-07","Q",
    "we conservatively assume that engagement and spending in recent viral hits will move toward underlying growth trends during Q3. Second, we note the fact that -over-year growth rates will face tougher comps in August and September as prior viral hits were at their peak during those months in 2024. And then if you look at Q4, we believe that some additional conservatism is warranted."),
 it(q,"业绩会问答","Grow a Garden","问：Grow a Garden能否持续；Chopra：用户偏年长、留存居前，好友同玩时长1.5-2倍，指引仍假设回落",NC,"2025-07","Q",
    "We did see Grow a Garden kind of skew a little older than platform average. So I think that's compelling audience expansion. And then in terms of the durability of the experience, I mean, it's obviously still early days, but we see some early signals that this can be a very sustainable level of engagement for the title. If you look at some of the charts we published on our homepage, you can see that it's still one of our top, if not the top retaining game on the platform. It's a game that is very social in nature, and that's an ingredient that we have seen be an indicator of sustainability. Users who play with friends tend to engage at anywhere from one and a half to two times the rate of non-coplay users."),
 an(q,"增长不止靠Grow a Garden：第11名后体验时长+47%、过半消费增量来自非前十；亚太靠翻译质量与扩容","2025-07",
    "逐字稿Chopra：11名及以后体验时长+47%、过半体验内消费增量来自非前十；信件p5：剔除Grow a Garden体验内消费仍+36%；Baszucki：亚太靠自动翻译质量、新加坡扩容，日本翻译达标后解锁"),
]
q="2025Q3"
data[q] = [
 it(q,"产品数据","Grow a Garden","Grow a Garden 7月同时在线近2200万刷新纪录；Steal a Brainrot 9月破2500万","","2025-09","L",
    "In July, Grow a Garden set what was then a world record for the most concurrent videogame players at nearly 22 million. Earlier this month, Steal a Brainrot eclipsed 25 million concurrent players."),
 it(q,"产品数据","Roblox","8月23日全平台同时在线逾4500万，靠自有数据中心加云端突发扩容承接","","2025-08","L",
    "multiple new records for concurrency, including over 45 million concurrent users on August 23, 2025. This level of concurrency has been enabled by cloud bursting technology launched earlier this year"),
 it(q,"产品数据","Roblox","Q3 Bookings同比：印尼+804%、印度+146%、日本+125%",DB,"2025-10","Q",
    "Japan 125%, India 146%. Indonesia, Bookings up 804% year-on-year."),
 it(q,"新品管线","Roblox","Q1初起要求使用通信功能的全体用户完成人脸年龄估算，并限制成人与陌生未成年人沟通","","2025-10","L",
    "We plan to require facial estimation for all users accessing communication functions, and to limit communication between adults and minors who do not know each other in real life."),
 it(q,"新品管线","Roblox","约1.8万创作者在Q3投放流量广告，环比+27%；其流量广告支出同比翻倍以上","","2025-10","L",
    "Approximately 18,000 creators used traffic driving ads in Q3, up 27% from Q2 and over 30 of our top 100 creators by engagement are using Ads Manager to grow their audience. Spend on traffic driving advertising by our creators more than doubled on a year-over-year basis, though total dollars remain modest."),
 it(q,"战略指引","Roblox","Chopra：2026年增速取决于开发者采用新技术的速度，基数高且安全新政或带来短期互动摩擦",NC,"2025-10","Q",
    "From a reported growth perspective in 2026, we think the adoption of these technologies will be a factor, meaning how quickly developers adopt some of these new capabilities will influence the growth rate, particularly given the tough compares that we know we'll have coming out of 2025. We're also conscious of the fact that the new safety policies we're rolling out, consistent with our commitment to being the gold standard for safety, may cause some short-term friction to engagement and bookings, but ultimately we think those are a magnifier of long-term growth."),
 it(q,"业绩会问答","Roblox","问：对手给创作者高分成，DevEx上调8.5%够吗；Baszucki：创作者看分成率×用户量×工具×上新速度",DB,"2025-10","Q",
    "one needs to multiply the DevEx rate by the volume of users on the platform, by the breadth of the creative tools, by the velocity that new creators can make new experiences."),
 an(q,"付费用户增速(+88%)快于DAU(+70%)：6月区域定价拉高东南亚付费渗透，但新兴地区占比升拉低人均变现","2025-10",
    "逐字稿Chopra：付费用户+88%高于用户+70%，区域定价6月上线；每付费用户Bookings下降来自地区结构；信件p3-4：印尼付费用户大增；Baszucki：Fish It在印尼走红"),
]
q="2025Q4"
data[q] = [
 it(q,"产品数据","Roblox","截至1月31日45%全球DAU完成年龄校验，其中U13占35%、13-17岁38%、18岁以上27%","","2026-01","L",
    "Through January 31, 45% of DAUs have age-checked. Of those who have age-checked, 35% are U13, 38% are between the ages of 13 and 17, and 27% are over 18 (O18)."),
 it(q,"产品数据","Roblox","年龄校验使互动增速承压中个位数、Bookings增速承压低个位数，流失时长多来自低活跃用户","","2026-01","L",
    "a mid-single-digit headwind to engagement growth and a low-single-digit headwind to bookings growth— as the lost Hours have largely come from less engaged users."),
 it(q,"产品数据","Roblox","Q4前十以外体验时长+68%、Robux消费+53%，贡献过半的消费增量","","2026-02","L",
    "experiences outside the top 10 saw 68% growth in engagement and 53% growth in Robux spending— both an acceleration relative to Q3. In fact, experiences outside the top 10 accounted for more than half of the growth in Robux spending this quarter."),
 it(q,"新品管线","Roblox","激励视频对超1000个品牌完播率超90%；1月上线新广告格式Homepage Feature","","2026-01","L",
    "For over 1,000 brands, Rewarded Video is delivering performance comparable to industry standards with completion rates of over 90% and viewability rates of 95%. We continue to work closely with creators to expand Rewarded Video supply, though we expect this will take some time to scale. Last month, we launched our new ad format, Homepage Feature."),
 it(q,"战略指引","Roblox","Baszucki：18岁以上用户增速超50%、变现高40%，技术路线转向射击、RPG、体育竞速",DB,"2026-02","Q",
    "We estimate our 18 and over cohort is growing at over 50%, and this cohort monetizes 40% higher than younger cohorts. We're optimizing our platform technically to facilitate growth of high monetizing genres popular with older users, such as shooters, RPGs, and sports and racing."),
 it(q,"战略指引","Roblox","Chopra：2026年Bookings指引+22-26%，不假设再出现Grow a Garden级爆款，因其无法预测",NC,"2026-02","Q",
    "We're expecting bookings growth of 22 to 26%. Those estimates are informed by the quality of the users that we saw come to our platform in 2025. It's informed by recent content trends that we've seen in early 2026. It reflects our confidence in the adoption of our age-checking technology and a number of things that we have planned in our roadmap related to our economy, discovery capabilities, and many other features. Now, importantly, our bookings guidance does not assume because we wouldn't be able to predict it, another viral hit of the magnitude of a grow a garden or a steal a brain run."),
 it(q,"业绩会问答","Roblox","问：Genie等AI世界模型的冲击；Baszucki：对手多在视频潜空间，Roblox是同步3D多人云空间",DB,"2026-02","Q",
    "a lot of the current work that you see out there, is operating in video latent space rather than synchronized 3D multiplayer cloud space."),
 an(q,"无新爆款仍高增：Q3-Q4新用户的互动、消费、留存与核心用户相近，长尾体验贡献过半消费增量","2026-02",
    "逐字稿Chopra：新用户互动、消费、留存与核心用户相近，前十以外增速更快；信件p8：前十以外贡献过半Robux消费增量"),
]
for q, items in data.items():
    (OUT/f"info_{q}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(q, len(items))
