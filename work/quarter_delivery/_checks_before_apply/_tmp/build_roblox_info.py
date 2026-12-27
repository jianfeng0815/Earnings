import json,re,sys
R='work/text/roblox/'
def pages(f):
    t=open(R+f,encoding='utf-8').read()
    if '=== PAGE' not in t: return {0:t}
    p=re.split(r'^=== PAGE (\d+) ===.*$',t,flags=re.M); d={}
    for i in range(1,len(p)-1,2): d[int(p[i])]=p[i+1]
    return d
def pat(x):
    out=[]
    for c in re.sub(r'\s+','',x):
        out.append("['\u2019]" if c in "'\u2019" else re.escape(c))
    return r'[\s\u200b]*'.join(out)
def sl(f,pg,a,b):
    ps=pages(f)
    for k in ([pg] if pg in ps else [])+list(ps):
        t=ps[k]
        m=re.search(pat(a)+r'.*?'+pat(b),t,flags=re.S)
        if m:
            sl.page=k
            return m.group(0).strip()
    raise AssertionError((f,a))
def it(q,typ,prod,text,date,f=None,pg=0,a=None,b=None,speaker='',basis=None):
    d={"q":q,"type":typ,"product":prod,"text":text,"speaker":speaker,"date":date}
    if typ=='分析': d['basis']=basis
    else:
        qt=sl(f,pg,a,b); d.update(file=f,page=(0 if pg==0 else sl.page),quote=qt)
    assert len(text)<=80,(len(text),text)
    return d
BAS='David Baszucki（联合创始人兼CEO）'; CH='Naveen Chopra（CFO）'
L1='2026Q1_presentation_Roblox_Presentation.txt'; T1='2026Q1_transcript_Roblox_Transcript.txt'
L2='2026Q2_presentation_Roblox_Shareholder_Letter.txt'; T2='2026Q2_transcript_Roblox_Transcript.txt'
T3='2026Q3_transcript_Roblox_Transcript.txt'
q1=[
it('2026Q1','产品数据','Roblox','年龄校验覆盖全球51%日活、美国65%；已校验用户中18岁以上占26%','2026-04',L1,1,'Through the end of Q1, 51% of global DAUs','in the U.S. 65% of DAUs have age-checked.'),
it('2026Q1','产品数据','Roblox','美国18岁以上用户DAU与时长均+40%，其中18-34岁+50%以上，变现高出50%以上','2026-04',L1,1,'In the U.S., DAUs and Hours for the O18 user cohort','monetize over 50% higher than our under 18'),
it('2026Q1','产品数据','Roblox','美加以外DAU+40%、美加+17%；日本DAU+96%、印度+84%，时长分别+101%、+91%','2026-04',T1,0,'DAUs in Japan grew 96%','hours in India grew 91% year-on-year.'),
it('2026Q1','新品管线','Roblox','6月8日起美国已校验18岁以上用户的游戏内消费，创作者有效分成由26.6%升至37.8%','2026-04',L1,1,'Starting June','to 37.8% from 26.6%.'),
it('2026Q1','新品管线','Roblox Plus','Roblox Plus订阅上线，4.99美元/月：平台出资折扣，创作者有效分成更高','2026-04',L1,1,'For $4.99 a month, Plus provides','higher effective earnings share on transactions from Plus subscribers.'),
it('2026Q1','战略指引','Roblox','推荐算法转向优化28天留存，Q2大规模实验预计拖累互动与Bookings，为拉动18岁以上用户','2026-04',L1,1,'We are currently experimenting with new algorithmic approaches','weigh on engagement and bookings while we optimize.'),
it('2026Q1','战略指引','Roblox','Chopra：全年Bookings指引下调至+8-12%，预计Q2 DAU环比下降、Q3恢复增长','2026-04',T1,0,'As a result, we are lowering our guidance for full year top line growth','return to sequential growth in Q3.',CH),
it('2026Q1','分析','Roblox','Bookings下修源于获客端：校验限聊削弱口碑、偏变现的推荐拉低商店评分，留存与变现仍稳','2026-04',basis='逐字稿Chopra：留存、互动、变现保持强劲，问题在新用户注册；Baszucki：限聊与推荐偏变现致应用商店评分下降，影响自然注册'),
]
q2=[
it('2026Q2','产品数据','Roblox','57%全球日活已校验（美、澳超70%），18岁以下美国达75%','2026-07',L2,1,'By the end of Q2, 57% of global DAUs have age-checked','75% in the U.S.'),
it('2026Q2','产品数据','Roblox','美国18岁以上DAU+32%、时长+27%，18-34岁DAU+42%；约占已校验DAU三分之一','2026-07',L2,1,'In Q2, O18 users represented 27% of DAUs','37% growth in Hours for the 18–34 cohort.'),
it('2026Q2','产品数据','Roblox','Animal Hospital、Grow a Garden 2、Kick a Lucky Block借新算法升入头部；前十仅占时长约20%','2026-07',L2,1,'our updated search and discovery algorithm','30% in the same time period three years ago.'),
it('2026Q2','新品管线','Build','Build提示词建游戏标签新西兰公测（9岁以上），基础版免费、高阶版付费','2026-07',L2,1,'Earlier this month, we announced','paid tiers for power users.'),
it('2026Q2','战略指引','Roblox','Chopra：Q3 Bookings指引同比-14%至-18%且停给全年指引，因推荐重留存压低年轻用户变现','2026-07',T2,0,'we forecast Q3 bookings to be between','year-over-year decline of 14% to 18%.',CH),
it('2026Q2','战略指引','Roblox','Baszucki：放开2D、单机、离线品类，因18岁以上占约2000亿美元全球游戏市场的80%','2026-07',L2,1,'Today, the global gaming market is approximately $200 billion','turn-based games on any device.',BAS),
it('2026Q2','业绩会问答','Roblox','问：逆风何时见顶；Chopra：互动并不弱，弱在每小时变现，Q3 DAU回升靠季节性与俄罗斯复网','2026-07',T2,0,'That\'s really not what we\'re seeing.','full quarter benefit from having Russia back online.',CH),
it('2026Q2','分析','Roblox','Bookings弱在每小时变现：2025爆款退潮、推荐偏留存、停售跨体验通行证，集中于美加年轻用户','2026-07',basis='信件p1与逐字稿Chopra：爆款时长转向低变现新作与常青游戏，推荐给高留存游戏更多曝光，停售跨体验game pass影响较小；互动与注册正常'),
]
q3=[
it('2026Q3','产品数据','Roblox','前100名体验80%以上用AI创作；Steal an Egg、Huss Valley两款近乎全AI创作，Q3进入同时在线前20','2026-10',T3,3,'Over the last month, more than 80% of the top 100 games','top 20 by concurrent players during Q3.'),
it('2026Q3','产品数据','Roblox Plus','Roblox+订阅用户已达数百万，人均时长为普通用户2倍、Robux消费7倍','2026-10',T3,4,'Roblox+ has scaled to millions.','7x higher on Robux spend.'),
it('2026Q3','产品数据','Roblox','美国13-17岁超80%已校验；聊天DAU环比+24%，校验越多聊天越多','2026-10',T3,10,'We\'ve shared a bit that over 80% of our daily users','we are seeing more chat activity.',BAS),
it('2026Q3','新品管线','Roblox Everywhere','Roblox Everywhere：2027上半年第一阶段由Roblox把精选头部游戏作为独立App上架应用商店','2026-10',T3,4,'In Phase 1, which we estimate will launch in the','major app stores.'),
it('2026Q3','新品管线','Build','Build在4国测试，50万用户已发布超7万款游戏；12月扩大到美国','2026-10',T3,5,'we\'ve tested with over 500,000 users','published with Roblox Build.'),
it('2026Q3','战略指引','Roblox','Chopra：Q4 Bookings同比降10-15%，因高基数与GTA发售小幅拖累，且不假设变现改善','2026-10',T3,6,'we expect Q4 bookings to decline by 10% to 15%','headwind from the release of GTA in the quarter.',CH),
it('2026Q3','战略指引','Roblox','Chopra：加码面向18岁以上的买量，付费获客用户留存、互动、变现均优于自然注册','2026-10',T3,6,'plan to continue to increase marketing spend','while also maintaining a high ROAS bar.',CH),
it('2026Q3','分析','Roblox','Q3 DAU环比增15M，欧洲与其他地区各+6M，与俄罗斯复网及季节性一致；美加ABPDAU同比-4%','2026-10',basis='Data Sheet p3：DAU环比 美加22→24、欧洲26→32、亚太41→42、其他34→40；p4：美加ABPDAU同比-4%；Q2逐字稿Chopra预期Q3享俄罗斯全季回归'),
]
for q,l in (('2026Q1',q1),('2026Q2',q2),('2026Q3',q3)):
    assert len(l)<=8
    json.dump(l,open(f'work/extract/roblox/parts/info_{q}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
