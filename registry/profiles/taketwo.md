# Take-Two 互动软件（Take-Two Interactive Software, NASDAQ:TTWO）

## 1. 基本口径
- 准则/币种/单位：US GAAP；美元；报表单位"百万美元"（10-Q/10-K/新闻稿均为 in millions，一位小数）→ Model 单位"百万美元"，factor=1。
- 财年：截至 3 月 31 日。自然季→财年季：自然 2024Q2(Apr–Jun)=FY25 Q1；2024Q3=FY25 Q2；2024Q4=FY25 Q3；2025Q1(Jan–Mar)=FY25 Q4（以 10-K 提供）；依此类推。2026Q2=FY27 Q1；2026Q3=FY27 Q2。文件名前缀为期末所在自然季。
- 披露方式：10-Q 同时给单季（Three Months）与财年累计（Six/Nine Months）。**直接抽单季 kind=Q**；累计另抽 YTD6/YTD9。
- 自然 Q1（Jan–Mar，文件 `*Q1_earnings_*_10K`）：10-K 只有全年数（kind=YTD12，q=该 Q1）。**Q4 单季=全年−前三季（Excel 公式还原，不要自己减）**。10-K 无季度表。但 Net Bookings 的 Q4 单季在 presentation/transcript 文字中有披露（如 2024Q1 presentation p4 "Q4 ACTUAL"），可抽 Q（来源 presentation 文字页）。
- 期末股本：10-K/10-Q 封面"As of <日期>, there were N shares of the Registrant's Common Stock outstanding, net of treasury stock"（原始股数，factor=0.000001→百万股；日期晚于期末，属封面口径，备注写明）。
- 新闻稿（Earnings Release）只在 2026Q2、2026Q3 有；其余季度的结果新闻稿材料中没有，以 10-Q/10-K + presentation + transcript 为准。

## 2. Model 指标表（按展示顺序）
首选来源缩写：10Q=该季 10-Q/10-K；ER=Earnings Release（仅 2026Q2/Q3）；PRES=presentation 文字页；TR=transcript。
| id | 中文标签 | 单位 | section | 原文行名 | 首选来源与位置 | 备注 |
|---|---|---|---|---|---|---|
| rev | GAAP 净收入 Total net revenue | 百万美元 | 损益 | Total net revenue | 10Q 合并损益表（Statements of Operations）；Q1 用 10-K | Q/YTD6/YTD9/YTD12 |
| rev_game | 净收入-游戏 | 百万美元 | 损益 | Net revenue: Game | 同上，损益表首行（2024Q3 10-Q p11 起） | 与 Advertising 合计=rev |
| rev_ad | 净收入-广告 | 百万美元 | 损益 | Net revenue: Advertising | 同上 | Zynga 相关广告业务 |
| gp | 毛利 | 百万美元 | 损益 | Gross profit | 10Q 损益表 | |
| gm | 毛利率 | % | 损益 | — | calc ratio gp/rev | |
| sm | 销售费用 | 百万美元 | 损益 | Selling and marketing | 10Q 损益表 | |
| rd | 研发费用 | 百万美元 | 损益 | Research and development | 10Q 损益表 | |
| ga | 管理费用 | 百万美元 | 损益 | General and administrative | 10Q 损益表 | |
| opinc | 营业利润(GAAP) | 百万美元 | 损益 | Income (loss) from operations | 10Q 损益表 | 多为亏损；含商誉减值(FY24/FY25) |
| ni | 净利润(GAAP) | 百万美元 | 损益 | Net income (loss) / Net loss | 10Q 损益表 | 公司无"归母"划分，整体净利即归母 |
| nb | Net Bookings（核心经营指标） | 百万美元 | 运营KPI | Net Bookings | 10Q MD&A "Operating Metric — Net Bookings" 表（单季+累计）；Q1 用 10-K 全年值(YTD12)；Q4 单季见 PRES "Q4 ACTUAL" | 非 GAAP 运营指标 |
| nb_yoy | Net Bookings 同比 | % | 运营KPI | — | calc yoy of nb | |
| nb_guide_fy | 公司全年 Net Bookings 指引-中值 | 百万美元 | 运营KPI | FY Net Bookings guidance / "Net Bookings $x TO $y" | 发布季度的 PRES 指引页（"FISCAL YEAR GUIDANCE: SELECT FINANCIAL DATA"）或 ER p3 Outlook；kind=YTD12，q=发布季度。上限/下限各开一行 nb_guide_fy_lo / nb_guide_fy_hi，不取中值 | 2024Q2 起 PRES 为图片，改抽 TR 的"outlook range of $x to $y billion"（billion→百万 factor=1000） |
| nb_guide_q_lo/hi | 下季 Net Bookings 指引下/上限 | 百万美元 | 运营KPI | Q# Net Bookings $x TO $y | PRES 指引页 / TR | 可选；kind=Q，q=被指引的季度 |
| rcs_nb | 经常性消费(RCS) Net Bookings | 百万美元 | 运营KPI | Net Bookings by content: Recurrent consumer spending | 仅 ER p10(Q)/p11(YTD6)；其余季度 10-Q 只给净收入口径 | 见 rcs_rev |
| rcs_nb_pct | RCS 占 Net Bookings 比 | % | 运营KPI | RCS "% of total" / "accounted for x% of total Net Bookings" | ER p10；其余季度 TR/PRES 文字 | 原文直接给占比，抽 raw 百分比 |
| rcs_growth | RCS 同比增速 | % | 运营KPI | "Recurrent Consumer Spending Growth (RCS)" / "RCS rose x%" | PRES p4 "SELECT FINANCIAL DATA ... ACTUAL"(2025Q1 起有文字)；2024Q2–2025Q1 PRES 为图片，改用 TR "Recurrent consumer spending rose/grew x%" | 2025Q1 PRES 文字不全，用 TR |
| rcs_rev | RCS 净收入 | 百万美元 | 运营KPI | Net revenue by content: Recurrent consumer spending | 10Q MD&A "Results of Operations" 表，及 Revenue note | 10-K 为全年 |
| fg_rev | 全游戏及其他净收入 | 百万美元 | 运营KPI | Full game and other | 同上 | |
| rcs_rev_pct | RCS 占净收入比 | % | 运营KPI | — | calc ratio rcs_rev/rev | |
| plat_mobile / plat_console / plat_pc | 净收入-手游/主机/PC及其他 | 百万美元 | 分部 | Net revenue by platform: Mobile / Console / PC and other | 10Q MD&A 表（10-Q 2025Q2 p15）；Revenue note | |
| nbplat_mobile / nbplat_console / nbplat_pc | Net Bookings-手游/主机/PC | 百万美元 | 分部 | Net Bookings by platform | **仅 ER**（2026Q2、2026Q3，p10/p11/p3） | 更早季度材料无此表，不抽 |
| dist_digital / dist_physical | 净收入-数字线上/实体零售 | 百万美元 | 分部 | Net revenue by distribution channel: Digital online / Physical retail and other | 10Q MD&A 表 | |
| nbdist_digital / nbdist_physical | Net Bookings-数字/实体 | 百万美元 | 分部 | Net Bookings by distribution channel | 仅 ER；亦可从 PRES p5 图表（2025Q2+ 文字页）交叉核对 | |
| geo_us / geo_intl | 净收入-美国/国际 | 百万美元 | 分部 | Net revenue recognized: United States / International | 10Q 分部与地域附注（Note 13 Segment Reporting and Geographic Information），10-Q 为单季+累计 | |
| nbgeo_us / nbgeo_intl | Net Bookings-美国/国际 | 百万美元 | 分部 | Net Bookings by geographic region | 仅 ER | |
| label_mix | 厂牌 Net Bookings 占比预测 | % | 产品 | "net bookings breakdown from our labels ... 50% Zynga, 31% 2K, 17% Rockstar" | TR（CFO 指引段），仅 2024Q1–2025Q1 transcript 提供；是**预测**不是实际 | 按需开 label_zynga/2k/rockstar 行，kind=YTD12，q=发布季度；Private Division 2024 年 10 月出售 |
| def_rev | 递延收入 | 百万美元 | 资产负债与现金 | Deferred revenue | 10Q 资产负债表 | PIT |
| cash | 现金及等价物 | 百万美元 | 资产负债与现金 | Cash and cash equivalents | 10Q 资产负债表 | PIT |
| cfo | 经营现金流 | 百万美元 | 资产负债与现金 | Net cash (used in) provided by operating activities | 10Q 现金流量表（YTD 累计，非单季） | kind=YTD6/9/12 |
| capex | 资本开支 | 百万美元 | 资产负债与现金 | Purchases of fixed assets | 同上 | YTD |
| shares_out | 期末股本 | 百万股 | 股本 | Registrant's Common Stock outstanding, net of treasury stock | 10Q/10K 封面 | PIT，factor 0.000001 |

说明：本公司只有一个经营/报告分部（Note 13），分部收入=按平台/渠道/地域/内容拆分。厂牌（Rockstar/2K/Zynga）收入不在财报中披露实际数，只有 TR 里的占比预测与 10-K 业务描述。营业利润仍为 GAAP；管理层的 Non-GAAP EBITDA 仅 ER 提供（2026Q2/Q3），可选行 ebitda_nongaap。

## 3. 产品与官方中文名
| 原名 | 官方中文名 | 来源 URL |
|---|---|---|
| Grand Theft Auto V | Grand Theft Auto V（无官方中文名；Steam 国区标题"Grand Theft Auto V 传承版/增强版"，侠盗猎车手为通行译名，不采用） | https://store.steampowered.com/app/271590/?l=schinese |
| Grand Theft Auto VI | 暂无官方中文名，保留原名 | — |
| Grand Theft Auto 系列 / GTA Online | 保留 GTA / Grand Theft Auto Online | — |
| Red Dead Redemption 2 | Red Dead Redemption 2（无官方中文名；荒野大镖客为通行译名，不采用） | https://store.steampowered.com/app/1174180/?l=schinese |
| NBA 2K26 / NBA 2K25 | NBA 2K26 / NBA 2K25（国区标题保留原名） | https://store.steampowered.com/app/3472040/?l=schinese |
| Borderlands 4 | 无主之地4（Steam 国区"无主之地®4"）；系列：无主之地 | https://store.steampowered.com/app/1285190/?l=schinese |
| Sid Meier's Civilization VII | 席德·梅尔的文明VII | https://store.steampowered.com/app/1295660/?l=schinese |
| Mafia: The Old Country | 四海兄弟：故乡 | https://store.steampowered.com/app/1941540/?l=schinese |
| WWE 2K26 / WWE 2K 系列 | 保留原名 | — |
| Toon Blast、Match Factory!、Empires & Puzzles、Words With Friends、Color Block Jam、Zynga Poker、Merge Dragons!、CSR 3、Top Goal | 保留原名（Zynga/Playtika 类手游无统一官方中文名；抽取前须再查 App Store 国区，查不到用原名） | — |
| Rockstar Games / 2K / Zynga / Gearbox / Private Division | 保留原名（Private Division 厂牌 2024 年 10 月已出售） | — |
| NBA 2K24 | NBA 2K24（无官方中文名） | https://store.steampowered.com/app/2338770/?l=schinese |
| NBA 2K25 | NBA 2K25（无官方中文名） | https://store.steampowered.com/app/2878980/?l=schinese |
| WWE 2K24 | WWE 2K24（无官方中文名） | https://store.steampowered.com/app/2315690/?l=schinese |
| Toon Blast | Toon Blast（App Store 国区无，无官方中文名） | Apple 国区查询无结果 |
| Match Factory! | Match Factory!（无官方中文名） | Apple 国区查询无结果 |
| Color Block Jam | Color Block Jam（无官方中文名） | Apple 国区查询无结果 |
| Empires & Puzzles | Empires & Puzzles（无官方中文名） | Apple 国区查询无结果 |
| Top Eleven | Top Eleven（无官方中文名） | Apple 国区查询无结果 |
| CSR | CSR（CSR Racing 系列，无官方中文名） | - |
| NBA 2K All-Star | 美职篮全明星 | App Store 国区（腾讯天游发行） |
| NBA 2K27 | NBA 2K27（无官方中文名） | https://store.steampowered.com/app/4356430/?l=schinese |
| WWE 2K26 | WWE 2K26（无官方中文名） | - |
| Words With Friends | Words With Friends（无官方中文名） | - |
| PGA TOUR 2K25 | PGA TOUR 2K25（无官方中文名） | https://store.steampowered.com/app/2385530/?l=schinese |
| WWE 2K25 | WWE 2K25（无官方中文名） | https://store.steampowered.com/app/2878960/?l=schinese |
| NBA 2K24 MyTeam | NBA 2K24 MyTeam（NBA 2K 内模式，无官方中文名） | Steam 国区无独立条目 |
| Toy Blast | Toy Blast（无官方中文名） | App Store 国区查无 |
| Star Wars: Hunters | Star Wars: Hunters（无官方中文名） | App Store 国区查无 |
| Game of Thrones: Legends | Game of Thrones: Legends（无官方中文名） | App Store 国区查无 |
注：表中"待官方确认"的项抽取时请再查一次；中文名未查实不得自造。

## 4. 人名与职务
| 正确写法 | 职务 | 转写稿常见错写 | 备注 |
|---|---|---|---|
| Strauss Zelnick | Chairman and CEO | Straus Zelnick | |
| Karl Slatoff | President | Carl Sladoff / Carl Slatoff / Carl Sladov | 部分转写稿一律作 Carl Sladoff |
| Lainie Goldstein | Chief Financial Officer | Lainey / Rainey / Laney / Lani / Lenny Goldstein | 称呼"Lainie" |
| Nicole Shevins | SVP Investor Relations and Corporate Communications | Nicole Shevin | 主持人 |
| Matthew Breitman | SVP, Chief Governance Officer & Corporate Secretary | — | 仅 8-K 签署人 |
| Alan Lewis | Head of Global Corporate Communications | — | 新闻稿联系人 |

## 5. 口径变化与重述
| 生效季度 | 内容 | 影响的指标 |
|---|---|---|
| 2024Q4 / 2025Q1 前后 | Private Division 厂牌 2024 年 10 月出售；10-K 描述由"Rockstar/2K/Private Division/Zynga"改为"Rockstar/2K/Zynga" | 厂牌占比预测 |
| 2025Q4 | Net Bookings 定义措辞删去"strategy guides"（2025Q4 10-Q 起"licensing fees, merchandise, in-game advertising, and publisher incentives"） | nb 口径基本不变 |
| 2026Q2 | 新增 Earnings Release 与 Net Bookings 按内容/平台/渠道/地域拆分表（此前材料中无） | nb 拆分、rcs_nb 只能从 2026Q2 起；上年同期值见同表右列(可做 restated_in) |
| FY24/FY25 | 大额商誉减值（FY24 $2,342.1，FY25 $3,545.2，见 2026Q1 10-K 年表）使 GAAP 营业利润/净利润严重失真，不可与 Net Bookings 同比对照 | opinc、ni |
| 持续 | 递延净收入调整：GAAP 收入与 Net Bookings 差额=递延变动；公司以 Net Bookings 为主要指引口径，RCS 指引口径为同比增速 | rev vs nb |

## 6. 材料已知问题
| 季度 | 文件 | 问题 | 处理 |
|---|---|---|---|
| 2024Q2 | presentation | 纯图片，仅 328 字 | 已知问题；RCS/指引改用 transcript |
| 2024Q3 | presentation | 纯图片，仅 316 字 | 同上 |
| 2024Q4 | presentation | 纯图片，仅 318 字 | 同上 |
| 2025Q1 | presentation | 18 页中 17 页无文本，仅 2465 字 | 同上 |
| 2026Q3 | 8-K XBOX Publisher License Agreement | 2026-09-28 与微软签订新的长期 XBOX 发行授权协议（生效日 2026-09-17）：覆盖全部 XBOX 设备；取代原有全部 XBOX 授权协议；微软按批发价和/或约定分成向公司支付数字产品收入，实体介质公司向微软付费用与版税；协议文本将作为 10-Q 附件提交 | 记录为"新品管线/战略"类信息来源，不含数字 |
| 2026Q3 | 两份 presentation（Q2FY27 Earnings 与 Investor Presentation Nov2026）+ Prepared Remarks + Transcript | 多份同季材料；指引页以 Q2FY27 Earnings Presentation 为准 | 每个 fact 指明文件 |
| 全部 Q1(自然) | 10-K | 无季度表；Q4 单季须公式还原；10-K 有全年按内容/平台/渠道收入（净收入口径） | 见 §1 |
| 2024Q1–2025Q1 | 无 Earnings Release | 平台/渠道/地域的 Net Bookings 拆分缺失 | 只抽净收入口径 |
