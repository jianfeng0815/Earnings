import json, sys
from pathlib import Path
EXT = Path("work/extract")
def load(slug,q):
    p=EXT/slug/"parts"/f"info_{q}.json"; return p, json.loads(p.read_text(encoding="utf-8"))
def save(p,d,orig_text):
    # preserve layout style: nintendo uses one-item-per-line, tencent uses indent=1
    if orig_text.startswith("[\n{"):
        s="[\n"+",\n".join(json.dumps(x,ensure_ascii=False,separators=(",",":")) for x in d)+"\n]\n"
    else:
        s=json.dumps(d,ensure_ascii=False,indent=1)+"\n"
    p.write_text(s,encoding="utf-8")
def edit(slug,q,prefix,fn):
    p,d=load(slug,q); orig=p.read_text(encoding="utf-8")
    hits=[i for i,x in enumerate(d) if x["text"].startswith(prefix)]
    assert len(hits)==1,(slug,q,prefix,hits)
    i=hits[0]
    if fn is None: d.pop(i)
    else: fn(d[i])
    save(p,d,orig)
def upd(**kw):
    def f(x): x.update(kw)
    return f

N="nintendo"; T="tencent"
# ---- nintendo ----
edit(N,"2024Q4","假日季派对新作各地畅销",None)          # #27 dup -> delete
edit(N,"2026Q3","Switch 2硬件低于上年首发期",None)       # #79 dup -> delete
edit(N,"2024Q3","上年王国之泪与电影的特殊因素不再",None)  # #20 dup -> delete
edit(N,"2025Q4","与Illumination合拍的",None)             # #52 dup -> delete
edit(N,"2026Q3","古川：《塞尔达传说》真人电影定于2027年上映",upd(
  text="别府：已建立院线上映加二次利用的电影盈利框架，利润可再投入业务、与主业形成乘数协同，2028年及以后继续投资电影与影像",
  speaker="别府（Yusuke Beppu，董事、Senior Executive Officer）"))       # #76
edit(N,"2024Q4","1月16日公布Switch 2",upd(speaker="古川俊太郎（社长）"))  # #23
edit(N,"2025Q4","问日本硬件占比超预期原因",upd(
  text="问日本硬件占比超预期原因：古川称《宝可梦传说 Z-A》Switch 2版与《卡比的驭天飞行者》促使日本用户换机比例高于海外，海外略弱于预期"))  # #54
edit(N,"2025Q1","上年王国之泪、惊奇拉动形成高基数",upd(
  text="上年王国之泪、惊奇拉动形成高基数，第9年的Switch硬软件同比回落，电影收入退坡拖累IP收入；《马力欧赛车8 豪华版》等旧作销售稳定"))  # #35
edit(N,"2024Q2","下半年阵容：",upd(
  text="后续阵容：《塞尔达传说 智慧的再现》定于9月26日、《超级马力欧派对 空前盛会》定于10月17日发售"))  # #11
edit(N,"2024Q3","《塞尔达传说 智慧的再现》9月26日发售",upd(
  text="《塞尔达传说 智慧的再现》9月发售至9月底售258万套；《纸片马力欧RPG》上半年累计194万套"))  # #14
# ---- tencent ----
edit(T,"2025Q3","本土增长靠新品放量与IP扩端",None)   # #52
edit(T,"2025Q1","本土增长由射击品类整体扩张驱动",None)  # #37
edit(T,"2026Q2","本土同比增量主要来自",None)          # #73
edit(T,"2024Q2","本土收入转正并非只靠DNF手游",upd(
  text="本土收入转正并非只靠DNF手游：《无畏契约》国服对同比增长的贡献几乎与DNF手游相当；本土流水增速快于收入，递延部分留待后续季度确认",
  basis="米歇尔：无畏契约国服上线对本土同比收入增长的贡献几乎与DNF手游相当，流水按会计要求递延、部分跨数年确认（transcript p0）；公告p6：本土收入恢复增长主要由无畏契约与DNF起源驱动，本土总流水增速超过收入增速"))  # #15
edit(T,"2025Q1","问多款射击能否都长青",upd(
  text="问多款射击能否都长青？米歇尔：射击每隔几年出现大逃杀、撤离等新玩法，扩大整体用户多于蚕食；三角洲高留存用户多玩撤离模式",
  quote="you may remember a few years ago, the sort of unlock of the battle royale mode, which in the West resulted in Fortnite becoming very popular, Call of Duty Warzone, PUBG all becoming popular. And that was a sort of step up, which meant that the overall genre expanded. In China, we saw that step up from battle royale. And then more recently, we've seen another step up through the popularity of so-called extraction shooter. And so, you know, I mentioned that the increase in usage for Peacekeeper Elite, which is the biggest first person action game in China, has been largely around the extraction shooter mode. You know, for Delta Force, most of the high retention users play extraction shooter mode. So, you know, we believe that every few years there are these new modalities of gameplay within first-person action that generally expand the overall audience more than they cannibalize."))  # #36
edit(T,"2026Q3","问AI原生游戏是威胁吗",upd(
  text="问AI原生游戏是否威胁？米歇尔：超休闲手游已现AI仿制品，但腾讯收入多来自多人长青游戏，开发运营难度高几个数量级，AI暂只能加速前期制作",
  quote="在某些游戏品类中，比如超休闲单机手游，出现大量由 AI 生成的仿制游戏，因为有人通过对现有游戏进行反编译，迅速制造出仿制品。近期，各大模型研发机构已采取措施阻止这种反编译或盗版行为，这似乎遏制了AI带来的抄袭现象。\n\n我们目前仍处于这一演进过程的早期阶段。我想表达的是，创造一款多平台、多模式的多人长青游戏，并不仅是要创造它，还要运营、维持并长期增长，其所需的工作量和专业知识，比开发一款超休闲单机手游大几个数量级。显然，我们大部分的游戏收入正是来自这类基于多玩家，玩法为主的跨平台、多模态的长青游戏。正如我在前面问题中提到的，AI 可以加速这一过程的某些环节，比如前期制作，有效构思游戏雏形。但就目前而言，AI 还无法完全接管主流的游戏开发或运营流程。"))  # #80
print("ok")
