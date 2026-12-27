import sys,io,json,re,pathlib
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=pathlib.Path("work/extract")
def page_text(slug,item):
    t=(pathlib.Path("work/text")/slug/item["file"]).read_text(encoding="utf-8")
    parts=re.split(r"^=== PAGE (\d+) ===.*$",t,flags=re.M)
    d={0:t}
    for i in range(1,len(parts)-1,2): d[int(parts[i])]=parts[i+1]
    return d.get(item["page"],d.get(0))
E={
# tencent
("tencent","2024Q1",0):("《荒野乱斗》2024Q1平均DAU同比翻倍以上、流水增至4倍以上",None),
("tencent","2024Q1",1):("《金铲铲之战》Q1日活创纪录；《穿越火线手游》《暗区突围》流水均创新高",None),
("tencent","2024Q2",0):("《荒野乱斗》2024Q2季均DAU创历史新高，流水同比增长超10倍",None),
("tencent","2024Q3",0):("《地下城与勇士：起源》Q4为巩固期，春节将推大版本以提升活跃与变现",None),
("tencent","2024Q3",6):("问三角洲变现偏弱？米歇尔：PvP先拉用户再渐进变现，其变现已优于以往大型PvP同期",None),
("tencent","2024Q4",1):(None,None),
("tencent","2025Q1",0):("《三角洲行动》2025年4月峰值DAU破1200万",None),
("tencent","2025Q1",1):("上线逾9年的《穿越火线手游》Q1流水创新高",None),
("tencent","2025Q1",2):("《无畏契约》国服Q1流水与平均DAU同比翻倍以上",None),
("tencent","2025Q1",3):("《三角洲行动》海外移动版4月21日上线，PC版5月Steam同时在线创新高，下半年推主机版",("For Delta Force outside China","version of Delta Force in the second half of this year.","page")),
("tencent","2025Q2",0):("《三角洲行动》2025年7月平均DAU突破2000万",("二零二五年七月的平均日活躍賬戶數突破2,000","流水前三1。","page")),
("tencent","2025Q3",1):("《三角洲行动》9月DAU超3000万，其中PC端超1000万",("achieving over 30 million daily active users","over 10 million daily active users on PC","page")),
("tencent","2025Q3",6):("米歇尔：三角洲从设计之初即支持平台化，将培育UGC、加入更多PvE内容并强化主播生态",None),
("tencent","2025Q4",1):("《皇室战争》Q4平均DAU与流水同比增至3倍以上创新高",None),
("tencent","2026Q1",3):("《洛克王国：世界》3月26日上线，首月平均DAU超1300万、留存高",None),
("tencent","2026Q2",1):(None,None),
("tencent","2026Q2",2):("Miniclip旗下《Arrows – Puzzle Escape》以应用内广告变现，带来强劲广告收入",None),
("tencent","2026Q3",3):("王者荣耀IP跨平台策略英雄卡牌新作HoK：ACE上线",("New cross-platform strategy hero card battler","comeback opportunities in every","page")),
("tencent","2026Q3",4):("《怪物猎人：旅人》（Monster Hunter Outlanders）10月29日上线",("Mobile action RPG launched on Oct","launched on Oct","page")),
# netease
("netease","2024Q2",0):("《七日世界》7月上线Steam峰值在线超23万；8月更新后全球下载超1000万",("attained over 230,000 peak concurrent users","10 million worldwide downloads.","page")),
("netease","2024Q2",1):("《第五人格》Q2收入超越Q1再创纪录，8月DAU新高",None),
("netease","2024Q2",2):("《永劫无间》手游7月底上线；带动端游/主机DAU新高，Steam在线纪录38万",None),
("netease","2024Q3",2):("《永劫无间》三周年Q3收入创纪录；手游7月上线",("All these activities collectively contributed","domestically in July to widespread market clients.","page")),
("netease","2024Q3",4):("《巅峰极速》8月登陆日本；《逆水寒》手游11月进港澳台",("In August, we brought Racing Master to Japan","market in November","page")),
("netease","2024Q3",6):("问《漫威争锋》潜力；丁磊：8月海外PC/主机大规模封测Steam好评率近95%，望开辟英雄射击新赛道",("the Steam positive review rate was close to 95%","The players' feedback are very positive.","page")),
("netease","2024Q4",0):("《漫威争锋》72小时玩家破1000万，至今累计超4000万",None),
("netease","2025Q1",3):("《七日世界》手游上线首周新增超600万；带动PC端同时在线+90%",("新日世界上线后在166个国家地区","PC side was steadily increased by 90%","page")),
("netease","2025Q1",4):("《界外狂潮》3月PC上线3天峰值在线超11万；4月29日随S1第二章更新登陆主机",("Within just three days of its PC launch","FragPunks also debuted on consoles","page")),
("netease","2025Q2",1):("《燕云十六声》截至7月底累计玩家超4000万",None),
("netease","2025Q2",2):("《第五人格》Q2季度收入再破纪录",None),
("netease","2025Q2",3):("《漫威秘法狂乱》6月25日全球上线；《全明星街球派对》5月22日全球发行",("Dunk City Dynasty gained substantial momentum","No. 2 in the U.S.","page")),
("netease","2025Q3",0):("《燕云十六声》Q3收入与MAU均创新高；11月14日海外PC/PS5上线两天峰值在线19万",("Driving continued growth in both revenue","peak of 190,000 concurrent players","page")),
("netease","2025Q3",3):("《命运：群星》8月28日全球上线，10月16日国服上线",None),
("netease","2025Q4",0):("《燕云十六声》全球累计玩家超8000万，12月国内单月收入与DAU创纪录",("surpassing 80 million cumulative players","daily active user on record in China in December","page")),
("netease","2026Q1",1):("《燕云十六声》海内外双线带动Q1季度收入再创纪录",None),
("netease","2026Q1",5):("问《燕云》海外潜力；胡志鹏：欧美玩家接受免费、非P2W模式，将扩平台与本地化",None),
("netease","2026Q2",2):("《燕云十六声》季度收入同比增、MAU创新高；海外Steam好评率保持87%以上",("positive reviews on Steam staying above 87%","achieving record-high monthly active users","page")),
("netease","2026Q3",1):("《阴阳师》9月十周年MAU创2022年来最高",None),
# krafton
("krafton","2024Q3",2):("《inZOI（云族裔）》主打AI技术与UGC",("Application of AI technology","user generated content","page")),
("krafton","2024Q4",1):("《Subnautica 2：异星水域》官方YouTube预告片播放超550万",("5.5M+ trailer views","official YT channel","quote")),
("krafton","2025Q1",3):("3月取得印度Nautilus Mobile控股权，获板球手游Real Cricket（累计下载2.5亿、MAU超1000万）",None),
("krafton","2025Q2",1):("《inZOI（云族裔）》销量北美29%、欧洲28%、亚洲25%，抢先体验期3000余名主播自发参与",None),
("krafton","2025Q4",3):("《幻兽帕鲁》手游2026年CBT；Neon Giant新作2027年发售，TGA预告播放超230万",None),
# ubisoft
("ubisoft","2024Q4",0):("《彩虹六号：围攻》12月月度ARPPU创历史新高",("culminating in December achieving the highest monthly ARPPU","in the game’s history.","page")),
# 37
("37","2024Q2",0):("《Puzzles & Survival》2020年上线后累计流水超百亿元",None),
("37","2024Q2",2):("巨兽SLG《Mecha Domination》4月欧美上线，吸引大量泛用户",("机械巨兽题","吸引了大量泛用户","page")),
("37","2024Q4",0):("《Puzzles & Survival》在中国港澳台、欧美、日本、韩国、越南等主要市场表现突出",("在中国港澳台","表现尤为亮眼","page")),
("37","2025Q1",0):(None,None),
("37","2025Q2",0):("《Puzzles & Chaos》全球玩家突破1500万",None),
("37","2025Q2",1):("《斗罗大陆：猎魂世界》2025年7月公测，上线前预约超千万",None),
("37","2025Q4",2):(None,None),
("37","2025Q4",3):("自研MMO《RO仙境传说：世界之旅》2026年1月港澳台上线，后拓东南亚",None),
("37","2026Q1",0):(None,None),
("37","2026Q2",0):("《Last Asylum: Plague》覆盖137个国家及地区，欧美俄韩表现好",None),
}
log={}
files={}
for slug in ["tencent","netease","nintendo","krafton","ubisoft","37"]:
    log[slug]={"deleted":[],"trimmed":[]}
for (slug,q,i),(newtext,qspec) in E.items():
    fp=ROOT/slug/"parts"/f"info_{q}.json"
    if fp not in files: files[fp]=json.loads(fp.read_text(encoding="utf-8"))
    arr=files[fp]; it=arr[i]
    rec={"file":f"info_{q}.json","index":i,"product":it.get("product"),"old_text":it["text"],"type":it.get("type")}
    if newtext is None:
        rec["action"]="deleted"
        log[slug]["deleted"].append(rec)
        arr[i]=None
    else:
        rec["action"]="trimmed"; rec["new_text"]=newtext
        if qspec:
            s,e,mode=qspec
            src=it["quote"] if mode=="quote" else page_text(slug,it)
            a=src.find(s); b=src.find(e,a)
            assert a>=0 and b>=0, (slug,q,i,s,e,mode,a,b)
            nq=src[a:b+len(e)]
            rec["old_quote"]=it["quote"]; rec["new_quote"]=nq
            it["quote"]=nq
        it["text"]=newtext
        log[slug]["trimmed"].append(rec)
for fp,arr in files.items():
    arr[:]=[x for x in arr if x is not None]
    fp.write_text(json.dumps(arr,ensure_ascii=False,indent=1),encoding="utf-8")
for slug in log:
    p=pathlib.Path("work/checks")/f"{slug}_clean_rank.json"
    p.write_text(json.dumps(log[slug],ensure_ascii=False,indent=1),encoding="utf-8")
    print(slug,"deleted",len(log[slug]["deleted"]),"trimmed",len(log[slug]["trimmed"]))
