# Roblox（Roblox Corporation, NYSE:RBLX）

## 1. 基本口径
- US GAAP；美元。报表单位：2024Q1–2025Q4（含 10-K）为"千美元"（in thousands，factor=0.001→百万美元）；**2026Q1 起 10-Q 改为"百万美元"**（in millions，整数，factor=1）。presentation/股东信：2025Q4 及以前损益表为千美元，2026Q1 起百万（正文多为 $x.x million）。Data Sheet 与 Supplemental 为百万。
- 财年=自然年，无映射；文件名前缀=自然季。Q4 单季：10-K 无季度表，**Q4 单季取 2024Q4/2025Q4 presentation（股东信）损益表的 Three Months 列**；或全年−前三季（Excel 还原）。
- 披露：10-Q 同时给单季与 YTD；DAU/Hours/ABPDAU/MUP 是"期间平均"，单季。
- 股本：10-Q/10-K 封面 "approximately N shares of Class A common stock and M of Class B common stock outstanding"（A+B，日期晚于期末，千股单位数字需 ×1e-6）；期末时点数优先取资产负债表/股东权益表 "Class A and Class B ... shares" 或 Data Sheet p5 "Shares of Class A and Class B Common stock outstanding"（百万）。
- **2026Q3 Investor Data Sheet（2026Q3_presentation_Roblox_Q3_2026_Investor_Data_Sheet.txt，5 页）**：含 Q1 FY24–Q3 FY26 全部季度与全年历史（损益 p1，收入/Bookings 及地区 p2，DAU/Hours 及地区 p3，ABPDAU/Payers p4，现金流/股本 p5）。文本提取为列序错乱的表格（行名与数值分行），**只能做交叉核对，不要直接作首选来源**；抽取时以当季材料为准，Data Sheet 用作 restated_in 对照（q=历史季度，restated_in=2026Q3，同样需 file/page/quote）。
- 2026Q3 的 earnings 文件是 Supplemental Materials（41 页，图表型幻灯片，数值多散落，需用 `page.py` 看原页）；**2026Q3 无 10-Q 文本**，GAAP 损益核心数以 Supplemental p3/p4/p10–p13/p35、p36 为准。

## 2. Model 指标表（按展示顺序）
首选来源：10Q=该季 10-Q/10-K；LTR=presentation（股东信 Shareholder Letter，Q1–Q4 2024 为"Presentation"，2026Q2 为 Shareholder Letter）；SUPP=2026Q3 Supplemental；DS=Data Sheet。
| id | 中文标签 | 单位 | section | 原文行名 | 首选来源与位置 | 备注 |
|---|---|---|---|---|---|---|
| rev | 营业收入 GAAP Revenue | 百万美元 | 损益 | Revenue | 10Q 损益表（千美元→×0.001）；2025Q4 取 LTR 损益表；2026Q3 SUPP p3 | |
| rev_yoy | 收入同比 | % | 损益 | — | calc yoy rev | |
| cor | 收入成本 | 百万美元 | 损益 | Cost of revenue | 10Q 损益表 | 支付渠道费，属"Four Main Expenses"之一 |
| devex | 开发者兑换费 Developer exchange fees | 百万美元 | 损益 | Developer exchange fees | 10Q 损益表；SUPP p19 有占收入/Bookings 比 | |
| infra_ts | 基础设施与信任安全 | 百万美元 | 损益 | Infrastructure and trust & safety | 10Q 损益表 | 注：LTR 另给口径 "certain infrastructure and trust & safety expenses"（不含折旧等）；SUPP p20 |
| rd | 研发费用 | 百万美元 | 损益 | Research and development | 10Q 损益表 | |
| ga | 管理费用 | 百万美元 | 损益 | General and administrative | 10Q 损益表 | 2026 年含州级和解法务费用 |
| sm | 销售费用 | 百万美元 | 损益 | Sales and marketing | 10Q 损益表 | |
| opex_total | 总成本费用 | 百万美元 | 损益 | Total costs and expenses | 10Q 损益表 | |
| opinc | 营业亏损 | 百万美元 | 损益 | Loss from operations | 10Q 损益表 | |
| ni_cons | 合并净亏损 | 百万美元 | 损益 | Consolidated net loss | 10Q 损益表 | 含少数股东（腾讯合资 Roblox China） |
| ni | 归母净亏损 | 百万美元 | 损益 | Net loss attributable to common stockholders | 10Q 损益表 | 2026Q3 用 SUPP |
| eps | 每股净亏损 | 美元 | 损益 | Net loss per share attributable to common stockholders, basic and diluted | 10Q 损益表 | factor=1 |
| bookings | Bookings（核心指标） | 百万美元 | 运营KPI | Bookings | 10Q MD&A "Non-GAAP Financial Measures—Bookings" 调节表（Revenue→Bookings）；2026Q3 SUPP p34 | 非 GAAP |
| bookings_yoy | Bookings 同比 | % | 运营KPI | — | calc yoy | |
| def_rev_chg | 递延收入变动 | 百万美元 | 运营KPI | Change in deferred revenue | 同上 Bookings 调节表 | Bookings−Revenue 差额的主体 |
| dau | 日活 DAUs（期间平均） | 百万 | 运营KPI | Average DAUs / Daily Active Users | LTR "Highlights" 与 Key metrics；10Q MD&A 脚注文字（如 "of our 151.5 million average DAUs"）；2026Q3 SUPP p6/p7 | 2024Q1 LTR p3 "DAUs were 77.7 million" |
| dau_yoy | DAU 同比 | % | 运营KPI | — | calc yoy | |
| hours | 使用时长 Hours engaged | 十亿小时 | 运营KPI | Hours Engaged | LTR（"Hours engaged: 39.6B"）；SUPP p8 | |
| abpdau | 人均 Bookings ABPDAU（总体） | 美元 | 运营KPI | Average Bookings per DAU / Total ABPDAU | **仅在 Data Sheet p4 与 SUPP p14 有总值**；10-Q 只给定义；前期 LTR 文字仅给增速，不抽。可由 calc ratio bookings/dau 还原，建议用公式行并以 DS 对照 | |
| mup | 月均付费用户 MUPs | 百万 | 运营KPI | Average Monthly Unique Payers | LTR 文字（"MUPs ... 18.9 million"）；SUPP p16 | |
| abpmup | 人均付费用户 Bookings | 美元 | 运营KPI | Average Bookings per Monthly Unique Payer | SUPP p16 / DS p4 | |
| dau_us / dau_eu / dau_apac / dau_row | DAU 分区：美加/欧洲/亚太/其他 | 百万 | 分部 | DAUs by region: US & Canada / Europe / APAC / ROW | **SUPP p7 与 DS p3（含 2024Q1–2026Q3 历史）；2026Q3 之前季度材料中仅有图表**，故首选 DS p3，当季材料只留文字增速（不抽 value） | DS 为交叉核对唯一来源→这些行可全部以 DS 为 file，q 为历史季度，restated_in=2026Q3 |
| hrs_us / hrs_eu / hrs_apac / hrs_row | Hours 分区 | 十亿小时 | 分部 | Hours Engaged by region | SUPP p9 / DS p3 | 同上 |
| bk_us / bk_eu / bk_apac / bk_row | Bookings 分区（按付款人账单国） | 百万美元 | 分部 | Bookings by region | SUPP p13 / DS p2 | 同上 |
| rev_us / rev_eu / rev_apac / rev_row | 收入分区（账单国） | 百万美元 | 分部 | Revenue by region: United States and Canada / Europe / Asia-Pacific, including Australia and New Zealand / Rest of world | **10Q 附注 3 "Revenue from Contracts with Customers"** 表（Three Months，千美元；2026Q1 起百万） | 这是唯一当季直接可抽的地区数据 |
| abpdau_us/eu/apac/row | ABPDAU 分区 | 美元 | 分部 | ABPDAU by region | SUPP p15 / DS p4 | 同 DAU 分区 |
| adj_ebitda | 调整后 EBITDA | 百万美元 | 损益 | Adjusted EBITDA | 10Q MD&A "Non-GAAP—Adjusted EBITDA" 调节表（2024Q1–2026Q2）；2026Q3 SUPP p35 | **仍披露，至 2026Q3 未取消**（见 §5） |
| sbc | 股权激励费用 | 百万美元 | 损益 | Stock-based compensation expense | 同上调节表 | |
| fcf | 自由现金流 | 百万美元 | 资产负债与现金 | Free cash flow | 10Q MD&A FCF 调节表（**10-Q 为 YTD 累计**；单季见 LTR/SUPP 表 p36）；kind=Q 取 LTR | 2025Q1/Q2 有 $30m 创作者付款延期影响，DS p5 脚注 |
| cfo | 经营现金流 | 百万美元 | 资产负债与现金 | Net cash and cash equivalents provided by operating activities | LTR（单季）；10Q（YTD） | |
| capex | 资本开支 | 百万美元 | 资产负债与现金 | Acquisition of property and equipment | 10Q 现金流量表（YTD）；SUPP p25 | |
| def_rev | 递延收入 | 百万美元 | 资产负债与现金 | Deferred revenue—current portion (+non-current) | 10Q 资产负债表 | PIT |
| devex_liab | 应计开发者兑换负债 | 百万美元 | 资产负债与现金 | Developer exchange liability | 10Q 资产负债表 | PIT |
| cash_inv | 现金及投资合计 | 十亿美元 | 资产负债与现金 | Total cash, cash equivalents, and investments | LTR / SUPP p23 | PIT |
| headcount | 期末员工数 | 人 | 运营KPI | Ending headcount | SUPP p21 / DS p5（"~2500"类约数，raw 含"~"则不适合） | 可选 |
| shares_out | 期末股本 A+B | 百万股 | 股本 | Shares of Class A and Class B Common stock outstanding | 10Q 资产负债表/股东权益表；DS p5 | PIT |

## 3. 产品与官方中文名
Roblox 以平台为主，逐字稿中被点名的头部体验（Grow a Garden、Dress to Impress、Brookhaven、Rivals、99 Nights in the Forest、Adopt Me）均无官方统一中文名，**保留原名**。仅"Roblox"本身国内由腾讯运营的版本为"罗布乐思"（Roblox China JV：腾讯关联方 Songhua 持 49%，Roblox 持 51%）。
| 原名 | 官方中文名 | 来源 |
|---|---|---|
| Roblox | 罗布乐思（国服，腾讯代理；国际版保留 Roblox） | 10-Q Note 12 描述合资；国服名需抽取前查官网 robloxchina.com 确认 |
| Roblox Studio | 保留原名 | — |
| Grow a Garden / Dress to Impress / Brookhaven / Rivals / 99 Nights in the Forest / Adopt Me! | 保留原名 | 无官方中文站（未逐项实查，取用前再查一次） |
| Robux | 保留 Robux | — |
| Steal a Brainrot | Steal a Brainrot（Roblox 体验，无官方中文名） | Roblox 股东信/逐字稿原名 |
| Ink Game | Ink Game（Roblox 体验，无官方中文名） | 同上 |
| Animal Hospital | Animal Hospital（Roblox 体验，无官方中文名） | 同上 |
| Grow a Garden 2 | Grow a Garden 2（Roblox 体验，无官方中文名） | 同上 |
| Kick a Lucky Block | Kick a Lucky Block（Roblox 体验，无官方中文名） | 同上 |
| Steal an Egg | Steal an Egg（Roblox 体验，无官方中文名） | 同上 |
| Huss Valley | Huss Valley（Roblox 体验，无官方中文名） | 同上 |
注：抽取时若 transcript 出现新体验名，需再查并追加。

## 4. 人名与职务
| 正确写法 | 职务 | 转写稿常见错写 | 备注 |
|---|---|---|---|
| David Baszucki | Founder/Co-founder, President, CEO & Chairman | David Bazzucchi / Buzuki / Bazzucchi / Baszuki | |
| Michael (Mike) Guthrie | CFO（至 2024Q2 宣布离任；2024Q1–2024Q3 逐字稿仍出场） | — | 2024Q2 逐字稿称其"decided to move on" |
| Naveen K. Chopra | CFO（2024Q4 起） | Naveen 偶有重复转写 | |
| Jaime Sue Morris | Head of Investor Relations（2026Q3 名单） | Jaime Morris | 主持人；早期季度另有 IR 主持人，抽取时看逐字稿首页 |

## 5. 口径变化与重述
| 生效季度 | 内容 | 影响的指标 |
|---|---|---|
| 2024Q1 | 股东信声明：不再在股东信/新闻稿提 Covenant Adjusted EBITDA（只在 10-Q/10-K 流动性章节计算）；仍披露 Adjusted EBITDA | adj_ebitda 口径=GAAP 合并净亏损剔除利息/税/折旧摊销/SBC/其他非常规项，**不含**递延收入变动调整 |
| 2025Q2 起 | 管理层用语"primary operating costs=developer exchange fees、personnel costs、certain infrastructure and trust & safety expenses" | 成本拆解 |
| 2026Q1 | 10-Q/股东信金额单位由千美元改为百万美元（无小数）；新增 age-check 披露：年龄分布基于 age-check 数据，**与历史自报口径不可比** | 全部金额 factor；年龄类信息 |
| 2026Q2 | 10-Q 调节表出现 "Legal settlement expenses"（州级青少年保护/数字安全和解）加回项，调整后 EBITDA 因此加回 $34m(Q2)/$91m(H1) | adj_ebitda 可比性 |
| **2026Q3** | **Supplemental 首次出现"Four Main Expenses"章节（p17–p21）：Cost of Revenue、Developer Exchange Fees、Certain Infrastructure & Trust & Safety Expense、Personnel Costs excl. SBC**，与 Data Sheet p1 同名；每项给占收入/Bookings 的比例与同比。**Adjusted EBITDA 2026Q3 仍披露（SUPP p4、p35；Q4 指引含 Adjusted EBITDA）——未取消。**"Four Main Expenses"是把此前"primary operating costs"的成本拆解格式化，生效季度=2026Q3（早期季度无此标题）。2026Q3 起公司不再提供 10-Q 文本到材料，改以 Supplemental 为主。 | cor/devex/infra/personnel 行 |
| 2023Q4 起 | Xbox 用户由 ROW 并入各自地区，早期数据 ROW 偏低 | 地区 DAU/Hours |
| DAU 重述 | 公司定期更新 DAU/Hours 计算方法（"legitimate users"），对历史不重述；Data Sheet 数值与当季原文可能不同，两者都要保留并以 restated_in 标记 | dau/hours |

## 6. 材料已知问题
| 季度 | 文件 | 问题 | 处理 |
|---|---|---|---|
| 2026Q3 | Investor Data Sheet | 首页前 6000 字无 2026/2027 年份（表头只有 "Q3 FY26"）；PDF 表格被拆列，行名与数值分行 | 抽取时需 page.py 看原页，核对列序 |
| 2026Q3 | Supplemental Materials | 41 页幻灯片，多数图表只剩零散数字，如 p6/p8/p10/p12/p14 仅标题，数值在图中不可得 | 数字类取 p3/p4/p28/p29/p34–p36 文字页；其余用 DS |
| 2026Q3 | 无 10-Q | 不能从 10-Q 抽损益明细 | 损益取 SUPP/DS，核心数交叉对 DS p1 |
| 全部 | 地区 DAU/Hours/Bookings/ABPDAU | 2024Q1–2026Q2 当季材料无数值表（只有文字增速），仅 DS 有历史 | 以 DS 为抽取源，restated_in=2026Q3 |
| 全部 | transcript | 说话人名转写错误多（见 §4） | 写 info 时统一用 §4 正确写法 |
