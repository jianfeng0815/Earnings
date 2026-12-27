import json,sys,glob
sys.stdout.reconfigure(encoding="utf-8")
B="D:/Claude-Workspace/Earnings/work/extract/netease/parts/"
E={
"info_2024Q1.json":{"《蛋仔派对》运营近两年DAU超4000万，持续加码UGC生态":dict(text="《蛋仔派对》运营近两年DAU超4000万")},
"info_2024Q4.json":{"Q4两大新品均在12月才上线":dict(
  text="Q4端游同比+57%来自《永劫无间》、大话2端游和多款代理游戏（管理层口径）；漫威争锋、燕云12月才上线，季内贡献时间短",
  basis="2024Q4_transcript p0：PC端游Q4同比+57%，“The Q4 growth was primarily driven by titles such as Naraka Bladepoint, Westworld Journey Online 2, and several licensed titles”；新闻稿p1：手游收入减少被PC游戏（含代理）增长部分抵消；漫威争锋12月6日上线、燕云12月底上线")},
"info_2025Q3.json":{"Q3增长主要来自存量产品改造而非新品":dict(
  text="Q3同比增长来自梦幻端游、蛋仔及新上线的燕云、漫威争锋和代理游戏（管理层口径）；梦幻端游无限服降门槛、蛋仔新玩法拉回流；新品主动收缩",
  basis="2025Q3_transcript p0/新闻稿p1：同比增长来自梦幻西游端游、蛋仔派对及newly launched燕云十六声、漫威争锋以及部分代理游戏；梦幻端游无限服取消点卡、PCU四连新高358万；蛋仔DAU回到历史峰值；胡志鹏称聚焦已成功产品")},
"info_2026Q2.json":{"Q2游戏增长仍由存量支撑":dict(
  text="Q2同比增长来自梦幻西游系列和燕云（管理层口径），蛋仔、逆水寒周年版拉动活跃；新品遗忘之海7月才上线且首发口碑受挫",
  basis="2026Q2_transcript p0/新闻稿p2：同比增长来自自研游戏梦幻西游系列和燕云十六声，环比下降因部分自研及代理游戏收入小幅下降；蛋仔MAU超1亿；逆水寒周年版首日活跃超1000万；遗忘之海7月国内上线、首发差评、新手门槛过高")},
}
for f,m in E.items():
    items=json.load(open(B+f,encoding="utf-8"))
    for it in items:
        for k,v in m.items():
            if it["text"].startswith(k): it.update(v); print(f,len(it["text"]),it["text"]); k=None
    open(B+f,"w",encoding="utf-8").write(json.dumps(items,ensure_ascii=False,indent=1)+"\n")
