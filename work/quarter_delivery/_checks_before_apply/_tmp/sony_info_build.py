import json, sys, pathlib
sys.stdout.reconfigure(encoding='utf-8')
P = pathlib.Path('work/extract/sony/parts')
PRE='2024Q1_presentation_Sony_Presentation.txt'
def it(q,t,prod,text,sp,date,f,pg,quote=None,basis=None):
    d={"q":q,"type":t,"product":prod,"text":text,"speaker":sp,"date":date}
    if t=='分析': d["basis"]=basis
    else: d.update({"file":f,"page":pg,"quote":quote})
    return d
Q={}
# ---------------- 2024Q1 (FY23 Q4, 2024-05-14) ----------------
f1p='2024Q1_presentation_Sony_Presentation.txt'; f1t='2024Q1_transcript_Sony_Transcript.txt'
Q['2024Q1']=[
it('2024Q1','产品数据','HELLDIVERS™ 绝地潜兵2',
 '《HELLDIVERS™ 绝地潜兵2》2月发售后12周PS5+PC累计售1200万套，超《God of War Ragnarök》同期纪录，成索尼最大PC热门作',
 '','2024-05',f1p,8,
 "the live service game Helldivers 2, released in February, has been a hit that far exceeded expectations, with cumulative sales for both PS5 and PC in the 12 weeks since its release to the beginning of May reaching 12 million copies, surpassing the record set by God of War Ragnarök in the same period after its release in 2022. • The game has become our biggest PC hit title to date"),
it('2024Q1','产品数据','PlayStation',
 '3月PS总游玩时长同比+15%，1-3月游玩时长为史上第二高（仅次于FY20疫情季）；月活增长靠PS5渗透、绝地潜兵2与第三方免费游戏',
 '','2024-03',f1p,8,
 "Thanks primarily to the growing penetration of PS5, as well as the success of Helldivers 2 and third-party free-to-play titles, the number of monthly active users across PS in March remained high at 118 million accounts, up 9% year-on-year. • Total play time on PS in the month of March increased 15% year-on-year, and, for the entire fourth quarter ended March 31, 2024, it reached the second highest level in history, second only to the fourth quarter of the fiscal year ended March 31, 2021"),
it('2024Q1','产品数据','PlayStation 5',
 'PS5截至3月末累计销量5920万台，接近PS4同期6000万台（PS4同期已累计降价100美元）；FY24预计PS5销量约1800万台',
 '','2024-03',f1p,8,
 "As of the end of March, cumulative unit sales of PS5 reached 59.2 million units, approaching the 60 million cumulative units sold of the PlayStation 4 (“PS4”), which had undergone price cuts of a total of 100 U.S. Dollars in the same period since its release. • We expect PS5 sales for this fiscal year to be approximately 18 million units."),
it('2024Q1','新品管线','命运2：终焉之形/星鸣特攻',
 'Bungie《命运2：终焉之形》定于6月4日上线；2023年收购的Firewalk工作室live service新作《星鸣特攻》定于年内发售',
 '','2024-05-14',f1p,8,
 "Destiny 2: The Final Shape, which is expected to be released by Bungie on June 4, and Concord, which is scheduled to be released this year by Firewalk Studios, which we acquired in 2023."),
it('2024Q1','战略指引','',
 'PS5进入周期后半段新增销量将逐步下降，但靠做大活跃用户与参与度、控制成本，叠加第一方增长，计划第5次中期计划内G&NS利润创新高',
 '','2024-05-14',f1p,10,
 "As we enter the second half of the console cycle, we expect the number of new PS5 units sold to gradually decline. However, by steadily maintaining and expanding the consistently increasing number of active users and user engagement, while also strengthening control over business costs, we believe that we will be able to steadily increase sales and profits from the PS platform going forward. • In addition to the stable earnings base on the PS platform, we are aiming to grow sales of first-party software, which we have been actively strengthening in recent years, and by doing so, we plan to achieve a new record high in profits in this segment during the 5th Mid-Range Plan."),
it('2024Q1','业绩会问答','',
 '问SIE新领导层：西野秀明（平台）与Hermen Hulst（工作室）双人掌舵，因SIE规模扩大、PS Studios战略地位上升，需更细更快决策',
 '十时裕树（总裁、COO兼CFO）','2024-05-14',f1t,4,
 "We chose Nishino and Hulst because they are well-versed in the platform business and studio business, respectively, and both gentlemen are experienced and talented individuals. The major difference is that there are now two leaders at the helm. This reflects not only the expansion in the size of SIE, but also the greater role that PlayStation Studios plays in Sony’s business strategy. For this reason, we need decision-making to be granular and timely"),
it('2024Q1','业绩会问答','Bungie',
 '问Bungie：FY23无利润贡献、FY24恐仍难贡献，正开发新IP大作；FY24收购相关费用约520亿日元，此后每年降20-30%至FY27上半年',
 '','2024-05-14',f1t,3,
 "There was no profit contribution from Bungie in FY2023. Bungie is currently working to develop new IP, which is expected to be a major title, and we have to carefully monitor the development status. It looks unlikely at present that Bungie itself will make a profit contribution in FY2024, either. However, Bungie’s development and operational capabilities are exceptional, and it has a title scheduled to be released in June 2024, so we look forward to seeing how it performs. Based on our current foreign exchange rate assumptions, we forecast approximately 52 billion yen in total acquisition-related expenses in FY2024, including acquisitions other than Bungie. We expect these costs to continue to be recorded roughly until the first half of FY2027, while such costs are expected to decline in stages at an annual rate of around 20%-30%."),
it('2024Q1','分析','',
 '1-3月G&NS利润创同季新高主要靠《HELLDIVERS™ 绝地潜兵2》多平台发售：非PS平台第一方收入为上年同期2.3倍，第一方销量+29%，抵消PS5出货下滑',
 '','',None,None,basis="Supplemental p10：Other Software FY23Q4 54,456 vs FY22Q4 24,048（百万日元）；First party titles 12.3 vs 9.5（百万套）；PS5 4.5 vs 6.3（百万台）；Presentation p7：Q4营业利润106.0十亿日元为该分部Q4新高；p8：绝地潜兵2多平台对上季销售与利润贡献显著"),
]
# ---------------- 2024Q2 (FY24 Q1, 2024-08-07) ----------------
f2p='2024Q2_presentation_Sony_Presentation.txt'; f2t='2024Q2_transcript_Sony_Transcript.txt'
Q['2024Q2']=[
it('2024Q2','产品数据','PlayStation',
 '无大作的季度里6月PS月活创6月历史新高（同比+7%）、总游玩时长同比+8%，靠PS5装机扩大与系列作品带动',
 '','2024-06',f2p,8,
 "Despite not releasing any tentpole titles, user engagement during the quarter remained high, driven primarily by an expanding PlayStation 5 (“PS5”) installed base and contributions from solid franchise software titles. The number of monthly active users of PlayStation (“PS”) was 116 million accounts, the highest number ever recorded for June, up 7% compared with the same month of the previous fiscal year, and total play time also increased 8%."),
it('2024Q2','产品数据','PlayStation Plus',
 '网络服务美元口径收入同比+13%，主因用户持续升级高档会员、PS Plus涨价推高ARPU',
 '','2024-06',f2p,8,
 "As for network services, U.S. dollar-based sales increased 13% year-on-year driven mainly by a steady shift to premium services and an increase in ARPU (average revenue per user) resulting from price revisions in PS Plus."),
it('2024Q2','产品数据','HELLDIVERS™ 绝地潜兵2/Ghost of Tsushima/命运2：终焉之形',
 '《HELLDIVERS™ 绝地潜兵2》表现好于5月预期；《Ghost of Tsushima》PC版（5月16日）与《命运2：终焉之形》也贡献了利润',
 '','2024-06',f2p,8,
 "Helldivers 2 is performing better than our May forecast, and the PC version of Ghost of Tsushima and the Destiny 2 expansion content The Final Shape are also contributing to earnings."),
it('2024Q2','新品管线','星鸣特攻/宇宙机器人/God of War Ragnarök',
 '8月推出live service新作《星鸣特攻》，9月推出《宇宙机器人》及《God of War Ragnarök》PC版',
 '','2024-08-07',f2p,8,
 "This month, we plan to launch our live service game Concord, followed in September by Astro Bot and the PC version of our smash hit title God of War Ragnarök."),
it('2024Q2','战略指引','',
 '新管理架构：平台事业群以维持并扩大活跃用户与参与度为优先；工作室事业群加强开发进度管理、优化项目，以持续推出热门作',
 '','2024-08-07',f2p,8,
 "Under the new management structure, the Platform Business Group is steadily maintaining and expanding the number of active users and user engagement as priority initiatives and intends to work to further strengthen the PS platform and establish a stable earnings base. Additionally, the Studio Business Group is strengthening its development schedule management and optimizing development projects in order to consistently and continuously release hit titles."),
it('2024Q2','业绩会问答','Bungie',
 '问工作室重组：Bungie重组为优化成本与组合，后台并入SIE；资源集中于《命运2》和《失落星船：马拉松》，其他职能与项目转PS Studios',
 '十时裕树（总裁、COO兼CFO）','2024-08-07',f2t,1,
 "We have currently announced the structural reform of Bungie. The purpose of this structural reform is to optimize our cost structure and portfolio. At the same time, we plan to integrate back-office functions with Sony Interactive Entertainment’s (SIE) studios to further increase efficiency. Bungie itself intends to focus its resources, including human resource, on the development of “Destiny 2” and the new live-service title “Marathon”"),
it('2024Q2','业绩会问答','',
 '问附加内容美元收入约+20%的构成：大部分来自第三方，第一方贡献很小；最大那款第三方作品及其他多款作品均在增长',
 '','2024-08-07',f2t,5,
 "I believe that your revenue from add-on content grew by roughly 20% on a dollar basis. What does that look like if you break it down between first-party and third-party content (major releases and other titles)? Also, you raised your full-year forecast, but after a strong first quarter, what are your assumptions for add-on content in the remaining quarters of the fiscal year? A: Our first-party titles made a slight contribution to the add-on content revenue growth, but it was mostly due to third-party titles. I cannot comment on individual titles, but we were helped by the biggest title that you likely have in mind, and several other titles are also showing solid growth."),
it('2024Q2','分析','',
 '第一方PS平台销量同比下降，但非PS平台第一方收入翻倍，说明第一方增量来自PC版（对马岛PC、绝地潜兵2）；附加内容与网络服务抵消PS5出货下滑',
 '','',None,None,basis="Supplemental p10：Other Software FY24Q1 33,103 vs FY23Q1 16,473；Add-on Content 290,864 vs 211,952；Network Services 159,346 vs 124,499（百万日元）；First party titles 6.0 vs 6.6（百万套）；PS5 2.4 vs 3.3（百万台）；Presentation p7称第一方软件销售增加；p8称Ghost of Tsushima PC版贡献利润"),
]
# ---------------- 2024Q3 (FY24 Q2, 2024-11-08) ----------------
f3p='2024Q3_presentation_Sony_Presentation.txt'; f3t='2024Q3_transcript_Sony_Transcript.txt'; f3s='2024Q3_earnings_Sony_Supplemental_Materials.txt'
Q['2024Q3']=[
it('2024Q3','产品数据','宇宙机器人',
 '《宇宙机器人》9月6日发售后9周销量超150万套；37%买家近两年未买过索尼第一方作品，年轻与家庭用户占比远高于其他作品',
 '','2024-11',f3p,9,
 "It is a hit which has sold over 1.5 million copies in the nine weeks since its release. • 37% of the users who purchased Astro Bot had not purchased a first-party title from us in the last two years. • The percentage of younger age groups and families purchasing the title was much higher than other titles"),
it('2024Q3','产品数据','Ghost of Tsushima',
 '《Ghost of Tsushima》（含导演剪辑版及5月16日上线的PC版）截至2024年8月11日全球累计销量1300万套',
 '','2024-08-11',f3s,11,
 "5/16/2024 2.4 7/19/2020 (3) 5.0 11/11/2020 (118) 6.5 3/22/2021 (249) 8.0 10/10/2021 (450) 9.7 7/3/2022 (716) 13.0 * 8/11/2024 (1,486)"),
it('2024Q3','产品数据','PlayStation/PlayStation Plus',
 '9月PS月活连续第8个季度同比增长，总游玩时长同比+14%；PS Plus美元收入同比+18%（升级高档会员与涨价推高ARPU）',
 '','2024-09',f3p,8,
 "marking the eighth consecutive quarter of growth compared to the same period of the previous year. • Total play time also increased 14% compared to the same month last year and 11% on a cumulative basis since the beginning of the current fiscal year compared to the same period of the previous fiscal year, demonstrating steady growth for the platform. • PS Plus is providing a stable base of earnings as sales on a U.S. dollar basis increased 18% year-on-year. This is due to an increase in ARPU (average revenue per user) primarily resulting from a shift to higher tiers of service and the impact of price revisions."),
it('2024Q3','新品管线','Ghost of Yōtei',
 '以《Ghost of Tsushima》续作《Ghost of Yōtei》为首，FY25起每年推出单机大作；本财年下半年第一方收益将低于上年同期高基数',
 '','2024-11-08',f3p,10,
 "In the studio business, we expect sales and profits to decline in the second half of this fiscal year compared to the same period of last fiscal year, when Marvel's Spider-Man 2 and Helldivers 2 were huge hits. However, we are making steady progress in the development of new titles and in improving our live service game processes. • Starting with Ghost of Yōtei, which is a sequel to the smash hit Ghost of Tsushima, we plan to continue releasing major single-player game titles every year from next fiscal year onwards."),
it('2024Q3','战略指引','星鸣特攻',
 '《星鸣特攻》上线后关停；中计期内改为单机大作（成熟IP、命中率高）+承担首发风险博上行的live service组合，并在各工作室共享成败经验',
 '','2024-11-08',f3p,9,
 "Helldivers 2 was a huge hit, while Concord ended up being shut down. We gained a lot of experience and learned a lot from both. • We intend to share the lessons learned from our successes and failures across our studios, including in the areas of title development management as well as the process of continually adding expanded content and scaling the service after its release, so as to strengthen our development management system. • We intend to build an optimal title portfolio during the current mid-range plan period that combines single-player games, which are our strength, and which have a higher predictability of becoming hits due to our proven IP, with live service games that pursue upside while taking on a certain amount of risk upon release."),
it('2024Q3','业绩会问答','星鸣特攻',
 '问live service两极结果：应更早做用户测试与内部评估，组织割裂致策划、开发、销售协同不畅；今后要错开第一方与第三方发售窗口防内部互蚀',
 '','2024-11-08',f3t,2,
 "there are some points that we should reflect on, such as the fact that we should have verified at an earlier stage when to implement user tests and internal evaluations. Also, due to a level of organizational fragmentation, the coordination of planning, development, and sales across the organization were not always carried out smoothly. Looking to the future, it will be necessary to select the most appropriate windows for first-party titles and third-party titles, and conduct title launches in a way that allows us to maximize our profits and avoid cannibalization within our platforms."),
it('2024Q3','业绩会问答','PS5 Pro',
 '问PS5 Pro定价近12万日元：维持全年PS5销量1800万台（下半年含促销）；Pro面向核心用户、占比不大，销售强于PS4 Pro同期预购，价格未拖累',
 '','2024-11-08',f3t,2,
 "With the launch of the PS5 Pro and some people suggesting that it may be difficult to reach a wide audience due to its price tag of nearly 120,000 yen, could you also provide figures on the sales plan for PS5 Pro for this fiscal year? A: We are maintaining our annual PS5 hardware unit sales forecast at 18 million units. For the first half of the fiscal year, sales for the first quarter were weaker than projected, and the sales for the second quarter were almost in line with our projections. Our forecast for the second half of the fiscal year is based on an assumption that we will implement a certain level of sales promotion. Also, in the first half, we were able to achieve this sell-through without price reductions, as was the case with the PS4 generation, so we think that it is reasonable to maintain our annual forecast at 18 million units. Furthermore, the number of PS5 Pro unit sales is included in our unit sales forecast. However, since PS5 Pro hardware has been targeted at high-end core users, it is not a large part of such forecast. We have received many opinions about the price, but so far, we have strong impression of the sales situation of PS5 Pro compared to the pre-order status of PS4 Pro in the same period, and we have not found that the price has a negative impact on our projections for the PS5 Pro unit sales."),
it('2024Q3','分析','',
 '7-9月利润创同季新高并非靠第一方：贡献依次为硬件（新款PS5降本且未降价）、第三方软件（体育与中国动作RPG新IP）、网络服务',
 '','',None,None,basis="Transcript p4：利润增量依次为硬件、第三方软件、网络服务，硬件盈利改善因新款PS5成本结构更优；Presentation p8：第三方新IP含体育作品与中国动作RPG；Supplemental p10：Digital Software FY24Q2 258,619 vs 200,984，Add-on 300,405 vs 222,112（百万日元），PS5 3.8 vs 4.9（百万台）；Presentation p7：营业利润138.8 vs 48.9十亿日元"),
]
# ---------------- 2024Q4 (FY24 Q3, 2025-02-13) ----------------
f4p='2024Q4_presentation_Sony_Presentation.txt'; f4t='2024Q4_transcript_Sony_Transcript.txt'
Q['2024Q4']=[
it('2024Q4','产品数据','PlayStation',
 '本季PS5买家超40%为新用户，PS4活跃用户降幅收窄，推动12月PS月活创史上新高；总游玩时长连续第7季同比增长',
 '','2024-12',f4p,8,
 "Total play time also increased 2% year-on-year, marking the seventh consecutive quarter of year-on-year growth. • More than 40% of users who purchased a PS5 during the quarter were new users. Combined with a moderation in the decrease of the number of PlayStation 4 (“PS4”) active users, this has contributed substantially to the increase of MAUs."),
it('2024Q4','产品数据','PlayStation 5',
 'PS5截至12月累计销量与PS4同期基本持平（PS5售价更高）；同期MAU约为PS4世代的1.4倍，公司归因于向下兼容与用户运营',
 '','2024-12',f4p,8,
 "Cumulative unit sales of PS5 from launch until the end of December are essentially the same level as the cumulative unit sales of PS4 for the same period of time since launch, even though PS5 had a higher price. • Furthermore, MAUs after the same amount of time has passed since launch have increased significantly by approximately 1.4 times. This shows that the user base for the PS platform has significantly expanded from the PS4 generation due to the PS5ʼs backward compatibility and our various user engagement initiatives."),
it('2024Q4','产品数据','PlayStation Plus',
 'PS Plus本季美元收入同比+20%，主因用户升级高档会员与涨价推高ARPU',
 '','2024-12',f4p,8,
 "As for PlayStation®Plus, revenue in the quarter increased 20% year-on-year on a U.S. dollar basis, primarily due to an increase in average revenue per user (“ARPU”) mainly due to a shift to higher tiers of service and the impact of price revisions."),
it('2024Q4','新品管线','Ghost of Yōtei/死亡搁浅2',
 'FY25将推出大作《Ghost of Yōtei》与《死亡搁浅2》，公司预计第一方软件收益进一步扩大',
 '','2025-02-13',f4p,10,
 "Next fiscal year, we plan to release games such as the major title Ghost of Yōtei and the sequel to the popular title Death Stranding, and we expect even further expansion in earnings from first-party software."),
it('2024Q4','战略指引','',
 '美国关税：G&NS等硬件业务近年推进供应链双轨化，并在美囤积一定战略库存，预计已实施及拟议的加征关税对本财年业绩影响轻微',
 '','2025-02-13',f4p,22,
 "In order to respond to various geopolitical risks in our G&NS, ET&S, and I&SS segments, which handle hardware, over the past few years we have been working to duplicate our supply chains and increase their flexibility. • Furthermore, we have been preparing recently by doing such things as stockpiling a certain level of strategic inventory in the U.S., and we expect the impact on our financial performance this fiscal year of the additional U.S. import tariffs that have been implemented or whose consideration has been announced at this point in time to be minor."),
it('2024Q4','战略指引','KADOKAWA',
 '2024年12月与KADOKAWA签资本业务合作、2025年1月认购新股成其最大股东；合作含扩大KADOKAWA游戏发行、IP影视化与动画全球发行',
 '','2025-01',f4p,16,
 "Further expand publishing of KADOKAWAʼs games Develop human resources to promote and expand virtual production • Now I would like to explain our strategic collaboration with KADOKAWA, which spans our three entertainment businesses. • We have collaborated with KADOKAWA on various projects in the past, but, following the conclusion of a capital and business alliance agreement in December and the assumption of a third-party allotment of new shares in January, we have become its largest shareholder."),
it('2024Q4','业绩会问答','',
 '问FY25游戏利润是否回落：G&NS已转为靠MAU积累的网络服务模式而非一次性主机销售，强势年后不必回落；FY25第一方与第三方作品阵容强',
 '','2025-02-13',f4t,2,
 "In the G&NS segment, we now operate on a network services business model that is based on growing our MAU rather than on one-off console sales as was the case in the past. This means that even when we come out of the gate strong, the business does not have to suffer from comparisons to that performance thereafter. Our next fiscal year looks especially promising as we anticipate the release of strong first-party and third-party titles."),
it('2024Q4','分析','',
 '上年同期有蜘蛛侠2高基数，本季第一方销量同比降近3成仍创Q3利润纪录：靠网络服务与第三方增收、PS5出货回升且单台促销费降约2成',
 '','',None,None,basis="Supplemental p10：First party titles FY24Q3 11.6 vs FY23Q3 16.2（百万套）；PS5 9.5 vs 8.2（百万台）；Network Services 176,915 vs 137,182（百万日元）；Presentation p7：营业利润118.1 vs 86.1十亿日元为Q3新高，驱动为网络服务、第三方软件与硬件亏损减少，PS5单台促销费同比降约20%，12月末PS5库存同比-46%"),
]
for q,items in Q.items():
    for x in items:
        print(q, x['type'], len(x['text']))
    (P/f'info_{q}.json').write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf-8')
