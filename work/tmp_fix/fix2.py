import json,sys,re,glob
sys.stdout.reconfigure(encoding="utf-8")
R="D:/Claude-Workspace/Earnings/"
def load(q): return json.load(open(R+f"work/extract/roblox/parts/info_{q}.json",encoding="utf-8"))
def save(q,p): json.dump(p,open(R+f"work/extract/roblox/parts/info_{q}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def txt(f): return open(glob.glob(R+f"work/text/roblox/{f}*.txt")[0],encoding="utf-8").read()
def find(p,pref):
    m=[x for x in p if x["text"].startswith(pref)]; assert len(m)==1,(pref,len(m)); return m[0]
DB="David Baszucki（联合创始人兼CEO）"
def ed(q,pref,**kw):
    p=load(q); x=find(p,pref); x.update(kw); save(q,p)
def dele(q,pref):
    p=load(q); x=find(p,pref); p.remove(x); save(q,p)
# 2025Q1
t=txt("2025Q1_presentation"); i=t.index("Year-over-year spending in Q1 2025")
s=t[i:]; j=s.index("grew only 5%")+len("grew only 5%")
q32=s[:j].replace("11\u201350","11-50"); print(repr(q32))
ed("2025Q1","第11-50名体验",text="第11-50名体验的消费同比翻倍以上（上年同期约+5%）",speaker="",file="2025Q1_presentation_Roblox_Presentation.txt",page=1,quote=q32)
ed("2025Q1","Baszucki：先抓品类",text="Baszucki：先抓品类扩张与DAU/时长增长，不急于抬高每小时Bookings；这些品类在业内年长用户中的变现通常高于Roblox")
# 2025Q2
ed("2025Q2","7月5款体验",text="7月5款体验DAU超1000万，含《Grow a Garden》《Steal a Brainrot》《Ink Game》，其中4款为近一年新作")
t=txt("2025Q2_presentation"); a=t.index("In June 2025, it set a world record"); b=t.index("32 million concurrent users")+len("32 million concurrent users")
q41=t[a:b]; print(len(q41))
ed("2025Q2","Grow a Garden同时在线",text="《Grow a Garden》7月同时在线近2200万（创世界纪录），平台峰值超3200万",product="Grow a Garden",file="2025Q2_presentation_Roblox_Presentation.txt",page=1,speaker="",quote=q41)
ed("2025Q2","Q2 Bookings同比",text="Q2 Bookings同比：菲律宾约+100%、韩国超+120%、印尼超+150%；亚太整体+75%")
ed("2025Q2","激励视频与Google",text="Chopra：激励视频已有近100家发行方接入Google整合")
ed("2025Q2","问：Grow a Garden",text="问：《Grow a Garden》能否持续；Chopra：用户偏年长、留存居前，社交属性强（平台共玩用户互动是非共玩的1.5-2倍）")
ed("2025Q2","增长不止靠Grow",text="增长不止靠《Grow a Garden》：第11名后体验时长+47%、过半消费增量来自非前十；亚太靠翻译质量与扩容")
ed("2025Q3","Grow a Garden 7月",text="《Steal a Brainrot》2025年9月同时在线破2500万",product="Steal a Brainrot",date="2025-09",quote="Earlier this month, Steal a Brainrot eclipsed 25 million concurrent players.")
ed("2025Q4","Chopra：2026年Bookings",text="Chopra：2026年Bookings指引+22-26%，不假设再出现《Grow a Garden》级爆款，因其无法预测")
ed("2026Q1","推荐算法转向",text="推荐算法转向优化28天留存，Q2大规模实验预计拖累互动与Bookings")
ed("2026Q2","Animal Hospital",text="《Animal Hospital》《Grow a Garden 2》《Kick a Lucky Block》借新算法升入头部；前十仅占时长约20%")
ed("2026Q2","Baszucki：放开2D",text="放开2D、单机、离线品类，因18岁以上占约2000亿美元全球游戏市场的80%",speaker="")
ed("2026Q3","前100名体验",text="前100名体验80%以上用AI创作；两款近乎全AI创作的《Steal an Egg》《Huss Valley》在Q3跻身热门",speaker=DB)
ed("2026Q3","Roblox+订阅",speaker=DB)
ed("2026Q3","Roblox Everywhere",speaker=DB)
ed("2026Q3","Build在4国",text="Build在4国测试，超50万用户已发布超7万款游戏；12月扩大到美国",speaker=DB)
ed("2026Q3","Q3 DAU环比",text="Q3 bookings超指引靠留存：RFY使季调留存创2021年来新高，DAU环比+12%；美国年轻用户变现仍弱，美加ABPDAU同比-4%",
   basis="2026Q3逐字稿p4/p6：Chopra称bookings超指引主要靠留存与互动，季调留存为2021年来最高，RFY推荐带新作快速起量，138M DAU同比+12%；美国年轻用户变现仍受压；Data Sheet p4：美加ABPDAU同比-4%")
