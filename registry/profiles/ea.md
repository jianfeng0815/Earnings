# EA（Electronic Arts Inc.，NASDAQ:EA，2026-08-04 私有化后注销）

## 1. 基本口径
- 准则 / 币种：US GAAP，美元；报表单位：**百万美元** → Model 单位百万美元，factor=1（EPS 不收）。
- 财年：截至 3 月 31 日。**自然季→财年季**：自然 2024Q1=FY24 Q4（10-K）；2024Q2=FY25 Q1（10-Q，Jun 季）；2024Q3=FY25 Q2；2024Q4=FY25 Q3；2025Q1=FY25 Q4（10-K）；2025Q2=FY26 Q1；2025Q3=FY26 Q2；2025Q4=FY26 Q3；2026Q1=FY26 Q4（10-K）；2026Q2=FY27 Q1（10-Q，**最后一份财报**，截至 2026-06-30）；2026Q3 仅 Form 15-12G。
- 季度披露方式：10-Q 与新闻稿均有「Three Months Ended」单季列 + 累计列（第二、三季 10-Q 另有 Six/Nine Months）。
- Q4 数字来源：10-K 只有全年；**新闻稿（ea_PressRelease）的 Q4 文件有「Three Months Ended March 31」单季列，直接抽 kind=Q**；10-K 抽 YTD12。新闻稿第 2 页有「Unaudited Supplemental Financial Information and Business Metrics」五季序列表（net revenue by composition/platform、deferred 变动、营业利润等），可用于核对。
- 期末股本：10-Q/10-K 封面「there were N shares of the Registrant's Common Stock … outstanding」，PIT，单位百万股（factor=0.000001），日期晚于季末，备注写明。
- 重要：EA 披露 **GAAP net revenue** 与 **net bookings**（= net revenue + change in deferred net revenue (online-enabled games)，非 GAAP 运营指标），两者都开行。

## 2. Model 指标表
| id | 中文标签 | 单位 | section | 原文行名 | 首选来源文件类型与位置 | 备注 |
|---|---|---|---|---|---|---|
| rev | 净收入（GAAP） | 百万美元 | 损益 | Net revenue / Total net revenue | 10Q/10K 损益表；新闻稿损益表 | |
| gp | 毛利 | 百万美元 | 损益 | Gross profit | 同上 | |
| gm | 毛利率 | % | 损益 | calc | ratio(gp, rev) | |
| rd | 研发费用 | 百万美元 | 损益 | Research and development | 同上 | |
| sm | 销售与营销费用 | 百万美元 | 损益 | Marketing and sales | 同上 | |
| oi | 营业利润 | 百万美元 | 损益 | Operating income | 同上 | |
| ni | 净利润 | 百万美元 | 损益 | Net income | 同上 | 无少数股东，即归母 |
| bookings | 净预订额 Net bookings | 百万美元 | 损益 | Net bookings / Total net bookings | 10Q MD&A「Net Bookings」计算表（Net revenue + Change in deferred net revenue (online-enabled games)）；新闻稿 Non-GAAP 附表 | 原文披露；新闻稿正文另给 “$1.262 billion” 十亿美元写法，取百万表 |
| def_chg | 递延净收入变动（联机游戏） | 百万美元 | 损益 | Change in deferred net revenue (online-enabled games) | 同上 | 负数=递延增加；bookings=rev+def_chg |
| deferred_bal | 递延净收入余额（联机游戏） | 百万美元 | 资产负债与现金 | Deferred net revenue (online-enabled games) | 资产负债表 / 新闻稿现金流下方 | PIT |
| fg_rev | 全游戏 Full game 净收入 | 百万美元 | 分部 | Full game | 10Q Note「Revenue」Net revenue by composition 表（Full game downloads + Packaged goods = Full game） | |
| fgd_rev | 　全游戏下载 | 百万美元 | 分部 | Full game downloads | 同上 | |
| pkg_rev | 　实体版 | 百万美元 | 分部 | Packaged goods | 同上 | |
| ls_rev | 实时服务及其他 Live services and other 净收入 | 百万美元 | 分部 | Live services and other | 同上；新闻稿 | 占比常超 70% |
| ls_share | 实时服务占净收入比 | % | 分部 | calc | ratio(ls_rev, rev) | |
| ls_bookings | 实时服务及其他净预订额 | 百万美元 | 分部 | Live services and other net bookings | 10Q MD&A 文字（“Live services and other net bookings were $X million”） | 仅文字披露，不一定每季有表；全游戏 net bookings 若文字给出也可开行，原文未给则不开 |
| console_rev | 主机净收入 | 百万美元 | 分部 | Console（早期 10Q 为 Total Consoles / Console）| 10Q Note「Revenue」Platform net revenue 表；新闻稿 | 行名 2024 年为 Console，新闻稿 PC & Other |
| pc_rev | PC 及其他净收入 | 百万美元 | 分部 | PC and other / PC & Other | 同上 | 含 PC，及部分授权 |
| mobile_rev | 手游净收入 | 百万美元 | 分部 | Mobile | 同上 | |
| na_rev | 北美净收入 | 百万美元 | 分部 | North America | 10Q Note 地区表 | |
| intl_rev | 国际净收入 | 百万美元 | 分部 | International | 同上 | |
| shares_out | 期末已发行股份数 | 百万股 | 股本 | shares of the Registrant's Common Stock … outstanding | 10Q/10K 封面 | PIT，如 2026Q1: 250,751,484（日期 2026-05-06，非季末） |
| rev_yoy | 净收入同比 | % | 损益 | calc | yoy(rev) | |

合计 22 行（含 4 个 calc）。EA 不披露 MAU/DAU 等玩家数，不开 KPI 行；管理层提及的产品数据放 info.json。

## 3. 产品与官方中文名
| 原名 | 官方中文名（无则原名） | 来源 URL |
|---|---|---|
| Battlefield 6 | 战地风云6 | https://store.steampowered.com/app/2807960/?l=schinese |
| EA SPORTS FC 26 | EA SPORTS FC™ 26（无中文名） | https://store.steampowered.com/app/3405690/?l=schinese |
| EA SPORTS FC 25 | EA SPORTS FC™ 25（原名） | https://store.steampowered.com/app/2669320/?l=schinese |
| Madden NFL 26 | Madden NFL 26（Steam 国区写 EA SPORTS™《Madden NFL 26》） | https://store.steampowered.com/app/3230400/?l=schinese |
| EA SPORTS College Football 26 | EA SPORTS College Football 26（Steam 国区无条目，原名） | 查询未命中 |
| EA SPORTS F1 25 | EA SPORTS F1 25（Steam 国区无条目，原名） | 查询未命中 |
| Apex Legends | Apex 英雄 | https://www.ea.com/zh-cn/games/apex-legends （EA 中文官网） |
| The Sims 4 | The Sims™ 4（模拟人生 4 为通行译名，Steam 国区条目名为原名） | https://store.steampowered.com/app/1222670/?l=schinese |
| Dragon Age: The Veilguard | 龙腾世纪：影障守护者 | https://store.steampowered.com/app/1845910/?l=schinese |
| Need for Speed Unbound | 极品飞车：不羁 | https://store.steampowered.com/app/1846380/?l=schinese |
| Split Fiction（EA Originals） | 双影奇境 | https://store.steampowered.com/app/2001120/?l=schinese |
| It Takes Two（EA Originals） | 双人成行 | https://store.steampowered.com/app/1426210/?l=schinese |
| Titanfall 2 | Titanfall® 2（原名） | https://store.steampowered.com/app/1237970/?l=schinese |
| FC Mobile / FC Online | FC Mobile / FC Online（原名，国服名未查） | — |
| Skate. | skate.（Steam 搜索无对应条目，原名） | 查询未命中 |
| Battlefield 2042 | 战地风云 2042 | https://store.steampowered.com/app/1517290/?l=schinese |
| Star Wars Jedi: Survivor | 星球大战 绝地：幸存者 | https://store.steampowered.com/app/1774580/?l=schinese |
| EA SPORTS FC 24 | EA SPORTS FC 24（无官方中文名） | https://store.steampowered.com/app/2195250/?l=schinese |
| Madden NFL 25 | EA SPORTS Madden NFL 25 | https://store.steampowered.com/app/2582560/?l=schinese |
| Madden NFL 24 | Madden NFL 24（Steam 国区未上架） | - |
| College Football 25 | College Football 25（Steam 国区未上架） | - |
| College Football 26 | College Football 26（Steam 国区未上架） | - |
| MySims: Cozy Bundle | MySims: Cozy Bundle（无官方中文名） | https://store.steampowered.com/app/1178552/?l=schinese |
| EA SPORTS UFC 6 | EA SPORTS UFC 6（无官方中文名） | https://www.ea.com/zh-cn/games/ufc/ufc-6 |
| Madden Mobile | Madden Mobile（无官方中文名） | App Store 国区未上架 |

## 4. 人名与职务
| 正确写法 | 职务 | 转写稿常见错写 | 备注 |
|---|---|---|---|
| Andrew Wilson | CEO and Director | | 主讲 |
| Stuart Canfield | EVP and CFO（10-K 官方名单 EVP & Chief Financial Officer） | | 主讲财务 |
| Laura Miele | President, EA Entertainment & Central Development（2025-01 起，10-K 披露；此前 EA Entertainment & Technology） | | 游戏业务负责人之一；现有逐字稿中未检出其姓名 |
| Investor Relations Host | 主持，无署名 | | 逐字稿用 “Investor Relations Host” 标签，不是人名 |
（已有逐字稿 2024Q1–2025Q2 共 7 份。分析师提问者姓名以逐字稿为准，档案不预列。）

## 5. 口径变化与重述
| 生效季度 | 内容 | 影响的指标 |
|---|---|---|
| 2024Q2 起 | 10-Q 平台表行名为 Console / PC and other / Mobile；新闻稿写 PC & Other；XBRL 称 TotalConsoles / PCAndOther / Mobile | console_rev、pc_rev、mobile_rev 行名随源变化，口径一致 |
| 2024Q2–2024Q4 | 10-Q 提及重组计划（预计 2024-12-31 前基本完成） | oi、ni（备注，不重述；未逐季核对重组费用位置） |
| 2025Q4（FY26 Q3 10-Q） | 2025-09-28 与 Oak-Eagle AcquireCo / Oak-Eagle MergerCo 签署并购协议（Proposed Merger） | 此后 10-Q/新闻稿含 merger 说明；2026Q2 10-Q 出现 merger 直接费用（计入 G&A），影响 oi 可比性 |
| 2026-08-04 | Merger Sub 并入 EA，EA 成为 Parent 全资子公司；2026-08-14 提交 Form 15-12G | 2026Q3 无财报；**最后一份财报=2026Q2（FY27 Q1，10-Q，截至 2026-06-30）** |

## 6. 材料已知问题
| 季度 | 文件 | 问题 | 处理 |
|---|---|---|---|
| 2025Q3–2026Q2（共 5 季） | Transcript | **缺逐字稿**（intake：2025Q3、2025Q4、2026Q1、2026Q2、2026Q3 缺） | 这些季度 info.json 只能用新闻稿/10-Q/10-K 文字；产品数据类只写原文披露的 |
| 2026Q3 | Form15-12G_Deregistration | 文本仅 2086 字，无财务数据 | 只记录“私有化完成、停止披露”事实，不开 facts |
| 2026Q2 | 无 ea_PressRelease | 只有 10-Q（材料里没有新闻稿；原因未核） | 全部从 10-Q 取；net bookings 取 MD&A 表 |
| 2024Q1/2025Q1/2026Q1 | 10K | 只有全年，无 Q4 单季 | Q4 取对应 ea_PressRelease「Three Months Ended March 31」列 |
| 2024Q2 起 | 各 10Q | 10-Q 表格列序：当期在前、上年同期在后 | 对照抽取按 1b 取上年同期列 |
