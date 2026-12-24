import json,sys
sys.stdout.reconfigure(encoding="utf-8")
def edit(slug,q,key,text=None,delete=False,**kw):
    p=f"work/extract/{slug}/parts/info_{q}.json"
    d=json.load(open(p,encoding="utf-8")); hit=[x for x in d if key in x["text"]]
    assert len(hit)==1,(q,key,len(hit))
    x=hit[0]
    if delete: d.remove(x)
    else:
        if text: x["text"]=text
        x.update(kw)
    json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
S="sony"
edit(S,"2024Q1","绝地潜兵2与第三方",text="3月PS总游玩时长同比+15%，1-3月游玩时长为史上第二高（仅次于FY20疫情季）；月活增长靠PS5渗透、《HELLDIVERS™ 绝地潜兵2》与第三方免费游戏")
edit(S,"2024Q2","对马岛PC",text="第一方PS平台销量同比下降，但非PS平台第一方收入翻倍，说明第一方增量来自PC版（《Ghost of Tsushima》PC版、《HELLDIVERS™ 绝地潜兵2》）；附加内容与网络服务抵消PS5出货下滑")
edit(S,"2026Q1","Metacritic 82",delete=True)
edit(S,"2026Q2","Metacritic 88",delete=True)
edit(S,"2024Q2","平台事业群以维持",delete=True)
edit(S,"2024Q4","问FY25游戏利润是否回落",text="问FY25 G&NS、I&SS上行/下行因素：G&NS已转为靠MAU积累的网络服务模式而非一次性主机销售，强势年后不必回落；FY25第一方与第三方作品阵容强")
edit(S,"2025Q1","陶琳：SIE",text="陶琳：SIE在西野秀明领导下由追求主机销量转向以MAU与参与度为核心并带来利润；第一方工作室心态已显著改变，改革仅过半、仍有上行空间")
edit(S,"2026Q2","4-6月分部利润增",basis="Presentation p2：OI +54.1十亿日元（+37%），汇率影响+19.1；正因素为美国关税退款与汇率，负因素为次世代平台投资与重组成本；销售端非第一方软件与硬件减少；7月预测上调同时计入FY26第一方路线图调整的负面影响；Transcript p0：集团预计全年关税退款约800亿日元，大部分已计入集团OI预测上调")
edit(S,"2024Q4","FY25计划推出",text="FY25计划推出《死亡搁浅》续作《死亡搁浅2》，公司预计第一方软件收益进一步扩大",product="死亡搁浅2")
edit(S,"2026Q2","《漫威斗魂》定于8月",text="《漫威斗魂》定于8月、《God of War Laufey》2027年2月发售，公司预计将接力拉动分部业绩",product="漫威斗魂/God of War Laufey")
T="taketwo"
edit(T,"2024Q3","同期比",text="《NBA 2K25》累计出货近450万套，同期比《NBA 2K24》ARPU有两位数增长、人均场次增40%")
edit(T,"2024Q1","年货体育",text="问《Grand Theft Auto VI》高基数后FY27如何增长；Strauss Zelnick（CEO）：靠整体管线、年货产品线与已重回增长的手游")
edit(T,"2026Q3","Netflix首播",text="《Grand Theft Auto VI》加长版实机演示在Netflix首播，首4天吸引3100万观众")
edit(T,"2026Q3","终极版销售",text="《Grand Theft Auto VI》预购远超初始预期仍不上调全年指引；预计全年《GTA》系列RCS增长主要来自含附加内容的终极版")
edit(T,"2025Q4","本季无新作",text="无大作首发，增量来自存量：《NBA 2K》《GTA》系列与多款手游超预期；10-Q称《NBA 2K》净收入增1.119亿美元",basis="10-Q p17：三个月净收入 +$339.2，NBA 2K +$111.9、Color Block Jam +$51.5、GTA +$43.8、Toon Blast! +$42.4；演示稿 p4：本季上线WWE 2K Mobile（Netflix）与RDR及Undead Nightmare新平台版，无大作首发；Net Bookings 17.57亿（指引15.5–16亿），表现好于预期的是NBA 2K、GTA系列及Toon Blast、Empires & Puzzles、Top Eleven等手游；RCS +23%")
edit(T,"2024Q4","重申2025年排期",text="2025年排期：《四海兄弟：故乡》夏季、《无主之地4》年底前发售",product="四海兄弟：故乡/无主之地4")
edit(T,"2024Q4","预购量创系列纪录",text="《席德·梅尔的文明VII》预购量创系列纪录；《PGA TOUR 2K25》、《WWE 2K25》分别2月28日、3月14日发售")
edit(T,"2025Q2","预告2带动",text="《Grand Theft Auto V》累计出货超2.15亿套；预告2与夏季更新带动参与度，《GTA Online》新玩家账户同比增超50%")
