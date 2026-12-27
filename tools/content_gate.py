"""Tier-2 本季要点 content-selection gate.

The user's review of the second-tier delivery: this is a game strategist's
quarterly brief, so financial restatements, non-game business metrics,
marketing vanity numbers and empty AI/strategy talk are junk. Only a fact about
games (product, KPI, launch, pipeline, platform, Q&A, game-level causation)
belongs in 本季要点.

This gate is a REJECTION rule only: a bad item makes the sealed answer fail,
and the pipeline re-asks from the same pinned evidence. It never edits an
answer, a quote, or a source. Kept separate from prompt text so both
hy4_verify.py (re-ask authority) and validate_extract.py (publication
authority) use exactly one rule.
"""
import re

# Explicit non-game / restated-financial / vanity topics. Deliberately narrow:
# a game item that merely mentions a currency or a revenue line as context
# is still rejected by the financial patterns, but the required GAME_ANCHOR
# check prevents false positives on ordinary product names.
NON_GAME = re.compile(
    r"演唱会|粉丝|热搜|社媒观看|社交媒体观看|social media views|城市改造|品牌曝光|"
    r"台北巨蛋|内容观看|视频观看|视频理解|创作者|主播|广告主|电商|物流|配送|"
    r"GMV|Shopee|Monee|算力|机柜|回购|增持|行政处罚|保留意见|诉讼|预计负债|"
    r"汇率|折算|每股收益|经营现金流|现金流净额|归母净利|扣非净利|净利润同比|"
    r"营业收入|营业利润|毛利率|营业成本|销售费用|管理费用|财务费用|研发费用|"
    r"广告收入|AI投入|AI能力|日均时长|总用户时长|月互动|正式会员|充电|"
    r"fan charging|Sparkle|直播电商|PUGV|跨年晚会|观看次数|views to date|"
    r"票房|授权收入|transmedia|广告take rate|ad load|广告变现|广告技术|"
    r"广告产品|广告效率|效果广告|AIGC|视频播放|视频播客|日均使用|用户价值|"
    r"股东回报|财务结构|减值|佣金率|支付比例|订单量|总订单|活跃买家|"
    r"卖家|广告支出|广告投放|广告预算|结构性壁垒|structural moats|"
    r"日本系列赛|Yokohama Stadium|总入场|入场约|Stadium|"
    r"优质内容|更易|更高效|长期价值|协同|生态|助力|聚焦|赋能", re.I)

FINANCIAL = re.compile(
    r"同比(增|降|减少|上升)?\s*\d|环比(增|降|减少|上升)?\s*\d|"
    r"营收|营业收入|净利|利润|毛利率|营业成本|现金流|每股收益|"
    r"汇率|折算|US\$1|RMB\s*\d|费用(同比|增|降|减少)|"
    r"Bookings|GAAP|EBITDA|调整后|财年|口径(为|按|：|:)", re.I)

# A real game-business item names a product/platform/pipeline/KPI/event.
GAME_ANCHOR = re.compile(
    r"《[^》]+》|<[^>]+>|游戏|手游|端游|主机|新作|新游|上线|发售|登陆|"
    r"公测|CBT|测试|版号|联动|版本|资料片|扩展包|预约|下载|"
    r"DAU|MAU|MPU|流水|销量|玩家|copies|units|bookings|"
    r"付费用户|活跃用户|Pipeline|IP|Steam|PlayStation|Xbox|Nintendo|Switch|"
    r"iOS|Android|PC/|콘솔|게임|Mobile game|PC online|"
    r"发布|发行|推出|同步|多平台|游艺机|pachislot|pachinko|"
    r"份|套|台|标题组合|工作室|开发资源|"
    r"扩张包|家用机|应用|开新服|OBT|更新|活动|销售占比|扩张|"
    r"update|release|launch|titles|gameplay|games|game|MMORPG|RPG|PCU|QAU|QPU|"
    # Product-level facts that name no Chinese game word: revenue-share tables,
    # anniversaries, DLC/pipeline and specific studio/project vocabulary.
    r"产品收入占比|收入占比|タイトル|Portfolio|AAA|开发周期|在研|PVE|商业化|"
    r"首日|首周|首月|出货|首发|Multi-platform|DLC|卡牌|对战|格斗|系列|"
    r"周年|作品|款|企划|ソフト|Pipeline Games|Garena|Free Fire|ELDEN RING|"
    r"DRAGON BALL|ONE PIECE|Sonic|Cyberpunk|Witcher|Lineage|Solo Leveling|"
    r"FGO|Azure Lane|内容更新|パチスロ|スマスロ|MMO|资料片|发售|销量|"
    r"份|套|台|扩张包|家用机|应用|OBT|销售占比|扩张|工作室|开发资源|"
    r"筐体|アミューズメント|遊技機|データカードダス|"
    # Official product/project names used by the pinned source tables and Q&A;
    # they are game-specific facts even when no Chinese game word appears.
    r"Shin Megami Tensei|Unicorn Overlord|Persona|AION|Odin|ArcheAge|"
    r"Songs of the Past|Fool.s Theory|MARVEL Contest of Champions|"
    r"Jackpot World|Lotsa Slots|The Seven Deadly Sins|GRAND CROSS|"
    r"RF ONLINE|Game of Thrones|Solo Leveling|Raven2|Cash Frenzy|Vengeance", re.I)

# Strong game-specific anchors: these may legitimately mention a financial
# line as the *causation* of a product KPI move (not as the point itself).
GAME_STRONG = re.compile(
    r"《[^》]+》|<[^>]+>|上线|发售|登陆|公测|CBT|联动|新作|新游|版本|"
    r"资料片|扩展包|销量|玩家|copies|units|游戏|手游|端游|主机|"
    r"DAU|MAU|付费用户|活跃用户|Pipeline|预约|下载|bookings|"
    r"首月|单季流水|充值|PCU|MAU|IP", re.I)

LABEL_PREFIX = re.compile(
    # The type lives in its own column, so a leading category label is
    # presentation noise: the model must not leak its schema into the text.
    r"^(分析|依据|报告|计划|战略指引|新品管线|产品数据|业绩会问答|"
    r"战略|报告归因|报告说明|依据报告|分析依据|依据[A-Z]\d+|"
    r"KPI|业绩会口径|当期变化|按[^\s]{0,8}口径)[：:｜|]\s*")

EVIDENCE_LEAK = re.compile(r"依据[A-Z]\d+|(?:^|[：:；，, ])(?![Qq][1-4][：:])[A-Z]\d+[：:]|basis\s*[:=]|src\s*[:=]|；依据表|依据表", re.I)


def _date_only(t):
    """Strip dates/periods so they don't count as a game-business fact."""
    return re.sub(r"20\d\d(?:[Qq][1-4]|年)?|\d{1,2}月\d{1,2}日|[Qq][1-4]|FY\d+|\d+[Qq]\d+", "", t)


def game_focus_issues(text, typ=""):
    """Return a list of reasons why this 本季要点 item is not deliverable."""
    t = str(text or "")
    if not t:
        return ["empty text"]
    e = []
    core = _date_only(t)
    # Strong non-game topics are rejected even when a game word appears:
    # 'AoV十周年台北巨蛋演唱会...#1热搜' must not pass because of 'AoV'.
    hard = re.search(
        r"演唱会|粉丝|热搜|社媒观看|social media views|城市改造|品牌曝光|台北巨蛋|"
        r"内容观看|视频观看|视频理解|创作者|主播|广告主|电商|物流|配送|"
        r"GMV|Shopee|Monee|算力|机柜|回购|增持|行政处罚|保留意见|诉讼|"
        r"仲裁|和解协议|裁决|纠纷|法院|判决书|和解金|"
        r"净销售额|营销法规|获取新用户|"
        r"股权|出资|有偿增资|可转债|受让方|股份买卖|买卖合同|支配力|"
        r"取得.{0,12}子公司股份|股东间合同|买入请求权|持股比例|连接公司|지배기업|당분기 중|"
        r"虚拟资产|代币|钱包|Token|Wallet|Swap|Staking|CeDeFi|"
        r" golf |골프사업|中止营业|出售预定|"
        r"映像音楽|影像配信|ライセンス|ガシャポン|カプセルトイ|店舗|"
        r"预计负债|汇率|折算|每股收益|经营现金流|现金流净额|每股收益|"
        r"归母净利|扣非净利|营业收入|营业利润|毛利率|营业成本|销售费用|"
        r"管理费用|财务费用|研发费用|广告收入|AI投入|AI能力|日均时长|"
        r"总用户时长|月互动|正式会员|充电|fan charging|Sparkle|直播电商|"
        r"PUGV|跨年晚会|观看次数|views to date|票房|授权收入|transmedia|"
        r"广告take rate|ad load|广告变现|广告技术|广告产品|广告效率|"
        r"效果广告|AIGC|视频播放|视频播客|日均使用|用户价值|股东回报|"
        r"财务结构|减值|佣金率|支付比例|订单量|总订单|活跃买家|卖家|"
        r"广告支出|广告投放|广告预算|结构性壁垒|structural moats|"
        r"日本系列赛|Yokohama Stadium|总入场|入场约|Stadium", t, re.I)
    if hard:
        e.append(f"non-game / financial / vanity topic: {hard.group()}")
    # 授权业务/影像配信整体叙述不是游戏产品事实；「授权策略游戏」等具名
    # 产品的上线与管线仍算游戏事实，由产品+日期/事件锚点判定。
    if re.search(r"(商品|服务|映像|影像|剧场|アニメ).{0,20}(授权|ライセンス|配信|全球展开)", t) or \
       re.search(r"ガシャポン|カプセルトイ", t):
        e.append("non-game / financial / vanity topic: 授权/零售业务")
    if NON_GAME.search(t):
        e.append(f"non-game / empty-talk wording: {NON_GAME.search(t).group()}")
    # A pure financial/accounting readout is rejected; a game-product item
    # that mentions a financial line as its causation is judged by the hard
    # topic / anchor rules instead (avoid false positives on product names).
    if FINANCIAL.search(t) and not GAME_STRONG.search(t) and not GAME_ANCHOR.search(core):
        e.append("financial restatement")
    if not GAME_ANCHOR.search(core):
        e.append("no game-business anchor")
    m = LABEL_PREFIX.match(t)
    if m:
        e.append(f"category label prefix: {m.group()}")
    if EVIDENCE_LEAK.search(t):
        e.append("evidence-id leak in text")
    return e
