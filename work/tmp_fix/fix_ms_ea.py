import sys,json,glob,os
sys.stdout.reconfigure(encoding='utf-8')
R='D:/Claude-Workspace/Earnings/'
def run(slug,edits,deletes,rejects):
    merged=json.load(open(R+f'work/extract/{slug}/info.json',encoding='utf-8'))['items']
    parts={}
    for f in glob.glob(R+f'work/extract/{slug}/parts/info_*.json'):
        parts[f]=json.load(open(f,encoding='utf-8'))
    def find(i):
        m=merged[i]
        for f,l in parts.items():
            for it in l:
                if it['q']==m['q'] and it['text']==m['text']: return f,it
        raise Exception(i)
    log=[]
    dels=[]
    for i,(note) in deletes.items():
        f,it=find(i); dels.append((f,it)); log.append({"ref":f"info#{i}","action":"deleted","note":note})
    for i,(ch,note) in edits.items():
        f,it=find(i); it.update(ch); log.append({"ref":f"info#{i}","action":"fixed","note":note})
    for i,note in rejects.items(): log.append({"ref":f"info#{i}","action":"rejected","note":note})
    for f,it in dels: parts[f].remove(it)
    for f,l in parts.items(): json.dump(l,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    log.sort(key=lambda x:int(x['ref'][5:]))
    json.dump(log,open(R+f'work/checks/{slug}_fix_info.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

T=lambda t:{"text":t}
TB=lambda t,b:{"text":t,"basis":b}
ms_e={
3:(T("动视并表拉动收入增速约4pt、拖累营业利润增速2pt，含9.35亿美元购买会计与整合成本；游戏超预期主要靠《使命召唤》"),"加《》，去掉复述"),
6:(T("《Fallout》剧集本季登陆Amazon Prime，《Fallout》系列在Game Pass游玩时长环比增至近5倍"),"加《》，改为增至近5倍"),
7:(T("本季发布会预告创纪录30款新作，18款（含《使命召唤：黑色行动 6》）进Game Pass；云游戏6月登陆Amazon Fire TV"),"月份按原文as of last month改6月，去掉'6月发布会'"),
14:(T("Hood：《使命召唤：黑色行动 6》进Game Pass且须联网、买断也分期确认，指引内容服务约持平，游戏收入因硬件高个位数下滑"),"档案作品名加《》"),
20:(TB("动视并表满一年后首个可比季：内容服务+2%靠Game Pass增长，超预期来自暴雪与动视内容（含《使命召唤》）；硬件-29%拖累游戏收入-7%","10-Q 2024Q4：Gaming revenue decreased $530 million or 7% ... Xbox hardware revenue decreased 29% ... Xbox content and services revenue increased 2% driven by growth in Xbox Game Pass；Hood：stronger than expected performance in Blizzard and Activision content, including Call of Duty"),"拆开两个口径的驱动，加《》"),
21:(T("PC Game Pass收入同比增长超45%"),"删排名"),
23:(T("《我的世界》同名电影上映后，游戏周活用户同比增长超75%"),"删票房排名"),
26:(TB("内容服务回升由Game Pass、《使命召唤》《我的世界》共同驱动；Hood称MPC毛利率+2pt部分来自游戏利润率改善","10-Q 2025Q1 p20：Xbox content and services revenue increased 8% driven by growth in Xbox Game Pass, Call of Duty, and Minecraft；Hood 2025-04-30：Gross margin percentage increased two points year over year, driven by strong execution on margin improvement in search and gaming"),"改为驱动为主，去掉增速复述"),
30:(T("《极限竞速：地平线 5》《上古卷轴IV：湮灭重制版》本季成功发售；在研游戏近40款"),"删排名"),
32:(TB("本季内容服务超预期来自第一方内容与Game Pass；全财年硬件因主机销量下降而下滑","Hood 2025-07-30：Xbox content and services revenue increased 13% ... driven by better-than-expected performance from first-party content and Xbox Game Pass；10-K FY25 p17：Xbox hardware revenue decreased 25% driven by lower volume of consoles sold"),"收窄到驱动，去掉增速复述与推断"),
34:(T("10月推出获好评的《Keeper》《忍者龙剑传4》《天外世界2》"),"本季改为10月，加《》"),
40:(TB("下滑从硬件扩散到内容：内容服务-5%且低于预期，Hood归因第一方内容并波及整个平台；上年同期第一方内容表现强；硬件-32%","Hood 2026-01-28：Xbox content and services revenue decreased 5% ... below expectations driven by first-party content with impact across the platform；10-Q 2025Q4 p19：Xbox content and services revenue decreased 5% on a prior year comparable that benefited from strong first-party content performance；Xbox hardware revenue decreased 32%"),"basis改正，去掉黑色行动6推断"),
41:(TB("本季游戏业务计提减值（未披露金额），与AI研发投入共同推高MPC营业费用6%及集团研发费用","10-Q 2025Q4 p19：Operating expenses increased $236 million or 6% driven by impairment charges in our Gaming business and research and development investments in compute capacity and AI talent；p20：Research and development expenses increased $587 million or 7% driven by investments in compute capacity and AI talent and impairment charges in our Gaming business"),"两因素并列"),
45:(TB("游戏减值及相关费用与研发投入共同推高MPC费用+7%；内容服务连续两季下滑，均归因上年同期第一方内容强","10-Q 2026Q1 p19：Xbox content and services revenue decreased 5%；Operating expenses increased $259 million or 7% driven by impairment and other related expenses in our Gaming business and continued investments in research and development compute capacity, AI talent, and data；2025Q4：内容服务-5%，上年同期第一方内容强"),"双因素，去掉硬件复述"),
46:(TB("收入降而毛利升：游戏收入-7%，MPC毛利+6%由搜索和游戏驱动；10-Q称成本降10%主要因硬件销售减少","10-Q 2026Q1 p19：Gaming revenue decreased $380 million or 7%；Gross margin increased $405 million or 6% driven by growth in Search advertising and Gaming；Cost of revenue decreased $584 million or 10% primarily driven by lower hardware sales"),"删原文没有的推断，改用10-Q成本说明"),
50:(T("重置落地：Gaming更名XBOX同季计提XBOX遣散费与减值（金额未披露），减值已连续三季；MPC分部毛利率因动视收购摊销减少而上升"),"写明MPC分部"),
55:(TB("MPC取消、XBOX并入新设的Devices and Consumer分部，该分部费用-3%由XBOX驱动（原因未披露），动视无形资产摊销减少推高利润率","10-Q 2026Q3 p8：creating ... the Devices and Consumer segment；Hood 2026-10-28：operating expenses decreased 3%, driven by XBOX ... operating margins increased ... driven by lower amortization of intangible assets from the Activision acquisition"),"去掉'重置后费用回落'因果"),
}
ms_d={9:"并入info#8的同一BMO问题，且无具体对象，删除",48:"纯数字指引无理由，删除（info#47已含重置与恢复增长）"}
run('microsoft',ms_e,ms_d,{})

E={
0:("全球足球系列FY24 net bookings增长high-teens%（约15–19%），为《EA SPORTS FC》更名后首年","加《》，high-teens不译十几"),
1:("《Madden NFL》系列FY24 net bookings创纪录、同比+6%；《Madden NFL 24》与《Madden Mobile》周均用户均双位数增长","加《》"),
3:("Andrew Wilson（CEO）：增长管线从FY25的《College Football》开始，借此为FY26及以后加速增长铺路","加《》"),
6:("《EA SPORTS College Football 25》7月上线首周独立玩家500万，另有50万人通过EA Play试玩","加《》"),
7:("《Madden NFL》系列本季延续增长：Ultimate Team周均用户与总net bookings均同比双位数增长","主语改系列，去推断"),
8:("《FC Mobile》财年Q1（4–6月）net bookings创同季纪录，付费用户获取双位数增长；《EA SPORTS FC》系列当前较前作中个位数增长","加《》"),
9:("Andrew Wilson（CEO）：《战地风云》新作是公司史上最具雄心的项目之一，集结最强团队；系列过去12个月玩家超2500万","加《》"),
10:("Stuart Canfield（CFO）：预计Q2为史上最大的Q2 net bookings，依据是《EA SPORTS College Football 25》首周创北美体育纪录参与","加《》"),
11:("问：《College Football 25》是否分流《Madden NFL》？Wilson：两者互补，相当比例玩家为新用户或两年以上回流，MVP合购包预购超预期","加《》"),
12:("问：《Apex 英雄》通行证改动遭玩家反对说明什么？Wilson：已按社区反馈迅速调整，不代表玩家付费意愿下降","加《》"),
13:("超指引靠《Madden NFL 24》《FC Online》《FC Mobile》；同比下滑因上年有《星球大战 绝地：幸存者》首发和世界杯红利，《Apex 英雄》内购下滑","加《》"),
14:("美式橄榄球（《College Football 25》+《Madden NFL 25》）Q2总游戏时长同比增超140%，新玩家翻倍以上；FY25 net bookings预计超10亿美元","加《》"),
16:("《Apex 英雄》22赛季前半段通行证免费开放，致本季net bookings低于预期；9月17日后半段上线后付费转化回到往季水平","改正因果，加《》"),
19:("Stuart Canfield（CFO）：FY25 net bookings指引上调至75–78亿美元；《Apex 英雄》预期下调，但核心实时服务仍保持中个位数增长","加《》"),
20:("问：《Apex 英雄》是否要推倒重做出2.0？Wilson：大型服务型游戏的续作几乎从未超过初代，将在现有版本上持续创新","加《》"),
22:("《EA SPORTS FC 25》：1月16日玩法大更新后召回超200万Ultimate Team玩家，留存超预期，年度最佳球队活动周末周活创新纪录","加《》"),
23:("Switch版《MySims: Cozy Bundle》超预期，超50%购买者为EA新用户；《The Sims》系列Q3 net bookings同比增长","加《》，用档案原名"),
25:("推出Battlefield Labs，邀玩家在发售前参与《战地风云》新作的测试与调优；新作预计FY26发售","加《》"),
26:("Stuart Canfield（CFO）：《龙腾世纪：影障守护者》的表现反映行业格局变化，说明须把资源重新分配给最大、潜力最高的机会","加《》"),
27:("Stuart Canfield（CFO）：凭《College Football 26》《战地风云》新作与《skate.》等新作阵容，FY26将回到增长","加《》，skate.按档案"),
28:("问：《Apex 英雄》修复进展？Wilson：累计玩家超2亿但走势长期不及预期；更大规模的改版将安排在《战地风云》新作上线之后","加《》"),
32:("《The Sims》系列Q4 net bookings同比增超30%，25周年庆与旧作重发带动玩家回流，休闲付费用户购买率提升","用档案原名"),
33:("Hazelight新IP《双影奇境》Q4（1–3月）上线后超预期，截至5月销量近400万份","月份去掉"),
43:("Stuart Canfield（CFO）：《College Football 25》去年因积压需求约50%销量集中在首周，今年需求回归常态，Q2美式橄榄球拖累8个点，下半年恢复增长","改正含义"),
45:("问：《战地风云6》营销有何不同？Wilson：投入超过以往任何一作，把《战地风云》当平台而非单品打造，4个工作室已开发4年","加《》"),
49:("《skate.》与《战地风云6》本季相继上线，公司称首发成功","删套话"),
61:("Andrew Wilson（CEO）：私有化债务融资已完成且投资者认购踊跃，与监管沟通顺利，期待完成交易（新闻稿另称仅剩少数监管审查）","仅剩少数审查改为新闻稿口径"),
}
ea_e={i:({"text":t},n) for i,(t,n) in E.items()}
ea_e[4]=({"text":"FY24实时服务净收入+1%主要靠全球足球Ultimate Team内购，《Apex 英雄》与休闲手游内购下滑部分抵消（net bookings则-2%）","basis":"10-K p17：live services and other net revenue FY24 +1%，主要由global football Ultimate Team extra content带动，被Apex Legends及casual mobile catalog portfolio extra content下滑部分抵消；live services net bookings decreased $105 million or 2 percent"},"写明净收入口径，加《》")
ea_e[5]=({"text":"FY24净收入增长靠《EA SPORTS FC 24》与《星球大战 绝地：幸存者》，被旧FIFA系列、《Apex 英雄》《战地风云 2042》下滑大部抵消","basis":"10-K p17：FY24净收入增加由EA SPORTS FC 24与Star Wars Jedi: Survivor带动（+21.05亿美元），被legacy FIFA、Apex Legends、Battlefield 2042下滑（-19.69亿美元）部分抵消"},"补legacy FIFA，去掉原文没有的定性")
ea_e[13][0]["basis"]=None
del ea_e[13][0]["basis"]
ea_e[21]=({"text":"实时服务增长来自两款美式橄榄球作品的Ultimate Team及FC内购，抵消《Apex 英雄》下滑；全游戏增长靠《EA SPORTS College Football 25》"},"加《》")
ea_e[29]=({"text":"实时服务下滑主因《EA SPORTS FC》UT与《Apex 英雄》内购减少；FC低于预期约一半因新作转化慢，其余为竞技玩家流失"},"加《》")
ea_e[63]=({"text":"实时服务占净收入由FY25的73%降至71%：《战地风云6》拉动全游戏净收入+7%，实时服务净收入-1%（《Apex 英雄》、《Madden NFL》UT下滑）","basis":"10-K FY26 p13/p16：digital live services and other占净收入71%（FY25为73%）；Full game net revenue $2,148m +7%，主要因Battlefield 6发售；Live services and other net revenue $5,383m -1%，主要因Apex Legends与Madden NFL Ultimate Team extra content下滑，global football增长部分抵消"},"净收入口径，不混用bookings")
ea_e={k:(v if isinstance(v[0],dict) else v) for k,v in ea_e.items()}
ea_d={}
run('ea',ea_e,ea_d,{42:"按总控规则战地6写《战地风云6》，与档案空格写法差异不改"})
