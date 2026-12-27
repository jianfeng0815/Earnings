import json,sys
sys.stdout.reconfigure(encoding="utf-8")
P="work/extract/microsoft/parts/info_%s.json"
def L(q): return json.load(open(P%q,encoding="utf-8"))
def S(q,d): json.dump(d,open(P%q,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
d=L("2024Q1")
d[1]["date"]="2024-03"
d[2]["text"]="Nadella：为把游戏带到更多玩家和设备，首次将4款第一方人气作品推上Switch和PlayStation（2024-04-25业绩会）"
d[2]["quote"]="We are committed to meeting players where they are by bringing great games to more people on more devices. We set third-quarter records for game streaming hours, console usage, and monthly active devices. And last month, we added our first Activision Blizzard title, Diablo 4, to our Game Pass service. Subscribers played over 10 million hours within the first 10 days, making it one of our biggest first-party Game Pass launches ever. We were also encouraged by ongoing success of Call of Duty's Modern Warfare 3, which is attracting new gamers and retaining franchise loyalists. Finally, we are expanding our games to new platforms, bringing four of our fan favorite titles to Nintendo Switch and Sony PlayStation for the first time."
S("2024Q1",d)
d=L("2024Q2")
d[1]["date"]="2024-04"
d[2]["text"]="6月发布会预告创纪录30款新作，18款（含《使命召唤：黑色行动 6》）将进Game Pass；云游戏5月登陆Amazon Fire TV"
d[2]["date"]="2024-06"
d[3]["quote"]="It comes with great assets for us to cover both the PC and the console. And then, of course, assets to cover mobile sockets, which we never had. So we feel that now we have both the content and the ability to access all the traditional high-scale platforms where people play games, which is great. the console, PC, and mobile. But we're also excited about these new sockets, right? I mean, the fact that even in this last quarter, we expanded xCloud to Amazon TV. I forget the name of what it's called, but that's the type of new access that really helps us a lot get, reach new gamers, or the same gamer everywhere they want to play. And that ultimately will show up in that software plus services and transaction revenue for us, which is really our long-term KPI."
d[5]["text"]="内生增长仍弱：内容服务+61%中58pt来自动视，第一方超预期被第三方内容部分抵消；硬件降幅从-31%扩大到-42%"
S("2024Q2",d)
d=L("2024Q3")
d[0]["date"]="2024-10-25"
d[1]["date"]="2024-09"
d[2]["text"]="Nadella：并购动视满一年，游戏转向靠更高利润率的内容与服务驱动长期增长，让玩家获取内容的方式多元化（2024-10-30）"
d[3]["text"]="Hood：黑色行动6进Game Pass且须联网，买断收入也分期确认，故指引下季内容服务约持平，游戏收入因硬件高个位数下滑"
d[3]["quote"]="And in gaming, we expect revenue to decline in the high single digits due to hardware. We expect Xbox content and services revenue growth to be relatively flat. We're excited about last week's launch of Call of Duty. where we saw the most Game Pass subscriber ads we've ever seen on a launch day. There are two things about the launch that are different than the Call of Duty launch a year ago, where revenue was mostly recognized in the quarter of purchase. First, the game is available on Game Pass. So for players who play through Game Pass, the subscription revenue is recognized over time. Second, The game requires an online connection to play, so even for players who purchase the standalone game, revenue recognition will also occur ratably over time."
S("2024Q3",d)
d=L("2024Q4")
d[0]["date"]="2024-12"; d[2]["date"]="2024-12"
d[3]["text"]="Nadella：游戏业务聚焦提升盈利能力，以更高利润率的内容和平台服务驱动长期增长，并称计划正在兑现（2025-01-29）"
d[3]["quote"]="We are focused on improving the profitability of the business in order to position it for long-term growth driven by higher margin content and platform services. And we are delivering on this plan."
S("2024Q4",d)
for q in ["2024Q1","2024Q2","2024Q3","2024Q4"]:
    for it in L(q): print(q,it["type"],len(it["text"]))
