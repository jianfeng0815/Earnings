import json,sys
sys.stdout.reconfigure(encoding="utf-8")
T="_transcript_Microsoft_Transcript.txt"
SN="Satya Nadella（董事长兼CEO）"; AH="Amy Hood（CFO）"
Q={}
Q["2024Q1"]=[
 dict(type="产品数据",product="暗黑破坏神 IV",text="《暗黑破坏神 IV》3月作为首款动视暴雪作品加入Game Pass，订阅用户上线10天游玩超1000万小时，为第一方入库最大首发之一",
  speaker=SN,date="2024-03",file="2024Q1"+T,page=0,
  quote="last month, we added our first Activision Blizzard title, Diablo 4, to our Game Pass service. Subscribers played over 10 million hours within the first 10 days, making it one of our biggest first-party Game Pass launches ever."),
 dict(type="产品数据",product="Xbox",text="Xbox游戏串流时长、主机使用量、月活设备数均创财年第三季度（1-3月）纪录",
  speaker=SN,date="2024-04-25",file="2024Q1"+T,page=0,
  quote="We set third-quarter records for game streaming hours, console usage, and monthly active devices."),
 dict(type="战略指引",product="Xbox",text="Nadella：为在更多设备上触达更多玩家，首次把4款第一方人气作品带到Switch和PlayStation（2024-04-25业绩会）",
  speaker=SN,date="2024-04-25",file="2024Q1"+T,page=0,
  quote="We are committed to meeting players where they are by bringing great games to more people on more devices. We set third-quarter records for game streaming hours, console usage, and monthly active devices. And last month, we added our first Activision Blizzard title"),
 dict(type="分析",product="动视暴雪",text="动视并表对集团是收入加法、利润减法：拉动收入增速约4pt但拖累营业利润增速2pt，含9.35亿美元购买会计与整合成本；游戏超预期主要靠使命召唤",
  speaker="",date="2024-04-25",
  basis="Amy Hood 2024-04-25业绩会：Activision contributed a net impact of approximately four points to revenue growth, was a two-point drag on operating income growth ... includes $935 million from purchase accounting adjustments, integration, and transaction-related costs；Results were ahead of expectations, primarily driven by call of duty"),
 dict(type="分析",product="Xbox",text="剔除并表后内生近乎停滞：内容与服务+62%中61pt来自动视，硬件-31%；Hood指引下季内容服务增长high 50s、其中约60pt来自动视",
  speaker="",date="2024-04-25",
  basis="10-Q 2024Q1：Xbox content and services revenue increased 62% driven by 61 points of net impact；Xbox hardware revenue decreased 31%；业绩会指引：Xbox content and services revenue growth in the high 50s, given by approximately 60 points of net impact from the Activision acquisition"),
]
# fix the strategy quote to the exact contiguous text about platforms
Q["2024Q1"][2]["quote"]="We are committed to meeting players where they are by bringing great games to more people on more devices."
Q["2024Q1"][2]["quote"]="Finally, we are expanding our games to new platforms, bringing four of our fan favorite titles to Nintendo Switch and Sony PlayStation for the first time."
Q["2024Q2"]=[
 dict(type="产品数据",product="Xbox",text="微软游戏跨平台与设备月活用户超5亿",
  speaker=SN,date="2024-07-30",file="2024Q2"+T,page=0,
  quote="We now have over 500 million monthly active users across platforms and devices"),
 dict(type="产品数据",product="Fallout",text="Fallout剧集本季登陆Amazon Prime后，Fallout系列在Game Pass的游玩时长环比增长近5倍",
  speaker=SN,date="2024-04~06",file="2024Q2"+T,page=0,
  quote="Fallout, for example, made its debut as a TV show on Amazon Prime this quarter. It was the second most watched title on the platform ever, and hours played on Game Pass for the Fallout franchise increased nearly 5x quarter over quarter."),
 dict(type="新品管线",product="使命召唤：黑色行动 6",text="6月发布会预告创纪录的30款新作，其中18款（含《使命召唤：黑色行动 6》）将进Game Pass；Game Pass Ultimate云游戏登陆Amazon Fire TV",
  speaker=SN,date="2024-06",file="2024Q2"+T,page=0,
  quote="We previewed a record 30 new titles at our showcase this quarter. 18 of them, such as Call of Duty, Black Ops 6, will be available on Game Pass. Game Pass Ultimate subscribers can now stream games directly on devices they already have, including, as of last month, Amazon Fire TVs."),
 dict(type="业绩会问答",product="动视暴雪",text="BMO问游戏长期增长：Nadella称收购动视补齐PC/主机内容和此前缺失的移动端，长期KPI是软件+服务+交易收入（2024-07-30）",
  speaker=SN,date="2024-07-30",file="2024Q2"+T,page=0,
  quote="It comes with great assets for us to cover both the PC and the console. And then, of course, assets to cover mobile sockets, which we never had."),
 dict(type="业绩会问答",product="Game Pass",text="Hood补充：游戏目标是把内容带到更多设备，做成订阅/软件年金型业务，并靠自有IP多渠道变现（2024-07-30）",
  speaker=AH,date="2024-07-30",file="2024Q2"+T,page=0,
  quote="the real goal here is to be able to take a broad set of content to more users in more places and really build what looks more like to us a software annuity and subscription business. with enhanced transactions and the ownership of IP"),
 dict(type="分析",product="Xbox",text="内生增长仍弱：内容服务+61%中58pt来自动视，第一方超预期被第三方内容拖累抵消；硬件降幅从-31%扩大到-42%",
  speaker="",date="2024-07-30",
  basis="Amy Hood 2024-07-30：Xbox content and services revenue increased 61% ... with 58 points of net impact from the Activision acquisition. Stronger-than-expected performance in first-party content was partially offset by third-party content performance. Xbox hardware revenue decreased 42%；2024Q1 硬件-31%"),
]
Q["2024Q3"]=[
 dict(type="产品数据",product="使命召唤：黑色行动 6",text="《使命召唤：黑色行动 6》10月首发为系列史上最大，首日玩家数和Game Pass当日新增订阅均创纪录；PS与Steam销量同比增超60%",
  speaker=SN,date="2024-10-25",file="2024Q3"+T,page=0,
  quote="Last week's launch of Black Ops 6 was the biggest Call of Duty release ever, setting a record for day one players as well as Game Pass subscriber ads on launch day. And unit sales on PlayStation and Steam were also up over 60% year over year."),
 dict(type="产品数据",product="Game Pass",text="Game Pass总收入和每订阅用户平均收入均创财年一季度（7-9月）纪录；游戏月活用户创新高",
  speaker=SN,date="2024-10-30",file="2024Q3"+T,page=0,
  quote="We set new records for monthly active users in the quarter as more players than ever play our games across devices and on the Xbox platform. Game Pass also set a new Q1 record for total revenue and average revenue per subscriber."),
 dict(type="战略指引",product="Xbox",text="Nadella：并购动视满一年，游戏转向以更高利润率的内容与服务驱动长期增长，减少对单一主机的依赖（2024-10-30）",
  speaker=SN,date="2024-10-30",file="2024Q3"+T,page=0,
  quote="One year since we closed our acquisition of Activision Blizzard King, we are focused on building a business position for long-term growth driven by higher margin content and services. You already see this transformation in our results as we diversify the ways that gamers access our content."),
 dict(type="战略指引",product="使命召唤：黑色行动 6",text="Hood：黑色行动6进Game Pass且须联网，买断收入也改为分期确认，故指引下季内容服务约持平、游戏收入因硬件降high single digit",
  speaker=AH,date="2024-10-30",file="2024Q3"+T,page=0,
  quote="And in gaming, we expect revenue to decline in the high single digits due to hardware. We expect Xbox content and services revenue growth to be relatively flat."),
 dict(type="分析",product="Xbox",text="内生增长回升：内容服务+61%中动视贡献53pt，剔除后约8pt（上季约3pt），第一方、第三方和主机均超预期；硬件-29%",
  speaker="",date="2024-10-30",
  basis="Amy Hood 2024-10-30：Results were ahead of expectation driven by stronger than expected performance in both first and third party content as well as consoles. Xbox content and services revenue increased 61% with 53 points of net impact；10-Q：Xbox hardware revenue decreased 29%；2024Q2 为61%含58pt"),
]
Q["2024Q4"]=[
 dict(type="产品数据",product="使命召唤：黑色行动 6",text="《使命召唤：黑色行动 6》首发季玩家数超过系列任何一款付费作品",
  speaker=SN,date="2024-10~12",file="2024Q4"+T,page=0,
  quote="saw more players in its launch quarter than any other paid release in the franchise history"),
 dict(type="产品数据",product="夺宝奇兵：古老之圈",text="《夺宝奇兵：古老之圈》（12月发售）玩家已超400万",
  speaker=SN,date="2025-01-29",file="2024Q4"+T,page=0,
  quote="Indiana Jones and The Great Circle, which has already been played by more than 4 million people"),
 dict(type="产品数据",product="Game Pass",text="Xbox云游戏本季串流1.4亿小时创纪录；Game Pass季度收入创新高，PC订阅用户增长超30%",
  speaker=SN,date="2024-10~12",file="2024Q4"+T,page=0,
  quote="We also continue to see strong momentum for Xbox cloud gaming with a record 140 million hours streamed this quarter. All Up Game Pass set a new quarterly record for revenue and grew its PC subscriber base by over 30% as we focus on driving fully paid subscribers across endpoints."),
 dict(type="战略指引",product="Xbox",text="Nadella：游戏业务聚焦提升利润率，以高毛利内容和平台服务驱动长期增长；Game Pass重点转向各端全价付费订阅（2025-01-29）",
  speaker=SN,date="2025-01-29",file="2024Q4"+T,page=0,
  quote="We are focused on improving the profitability of the business in order to position it for long-term growth driven by higher margin content and platform services."),
 dict(type="战略指引",product="Game Pass",text="Hood指引下季内容与服务增长低至中个位数，靠第一方内容与Game Pass驱动，硬件继续同比下滑（2025-01-29）",
  speaker=AH,date="2025-01-29",file="2024Q4"+T,page=0,
  quote="We expect Xbox content and services revenue growth to be in the low to mid single digits, driven by first-party content, as well as Xbox Game Pass. Hardware revenue will decline year over year."),
 dict(type="分析",product="Xbox",text="动视并表满一年后首个可比季：内容服务仅+2%（靠Game Pass和使命召唤），硬件-29%拖累游戏收入-7%，但MPC费用降1%主要来自游戏",
  speaker="",date="2025-01-29",
  basis="10-Q 2024Q4：Gaming revenue decreased $530 million or 7% ... Xbox hardware revenue decreased 29% ... Xbox content and services revenue increased 2% driven by growth in Xbox Game Pass；Operating expenses decreased $57 million or 1% primarily driven by Gaming；Hood：stronger than expected performance in Blizzard and Activision content, including Call of Duty"),
]
for q,items in Q.items():
    for it in items:
        it["q"]=q
        if it["type"]=="分析": it.setdefault("file",""); it.setdefault("page",0); it.setdefault("quote","")
        print(q,len(it["text"]),it["text"])
    json.dump(items,open(f"work/extract/microsoft/parts/info_{q}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
