# 微软游戏（Microsoft Corporation，仅游戏相关，NASDAQ:MSFT）

## 1. 基本口径
- 准则 / 币种：US GAAP，美元；报表单位：**百万美元** → Model 单位百万美元，factor=1（增速行为 %）。
- 财年：截至 6 月 30 日。**自然季→财年季**：自然 2024Q1=FY24 Q3（1–3月，10-Q）；2024Q2=FY24 Q4（4–6月，**10-K**）；2024Q3=FY25 Q1（7–9月，10-Q）；2024Q4=FY25 Q2（10–12月，10-Q）；2025Q1=FY25 Q3；2025Q2=FY25 Q4（10-K）；2025Q3=FY26 Q1；2025Q4=FY26 Q2；2026Q1=FY26 Q3；2026Q2=FY26 Q4（10-K）；2026Q3=FY27 Q1；文件名前缀与此一致。
- 季度披露方式：10-Q 有「Three Months Ended」单季列 + 累计列（自然 Q4 的 10-Q 含 Six Months=YTD6；自然 Q1 的 10-Q 含 Nine Months=YTD9；自然 Q3 的 10-Q 只有单季）。Earnings Release 也有单季。
- **自然 Q2（财年 Q4）单季**：10-K 只有全年（kind=YTD12），Q4 单季由全年减前三季。抽法：10-K 抽 YTD12；同财年自然 Q3 的 Q、自然 Q4 的 YTD6、自然 Q1 的 YTD9 都抽出，让 Excel 公式还原；**Earnings Release 通常另有 Q4 单季列（Three Months Ended June 30），可直接抽 kind=Q**（10-K 文件里只作 YTD12）。
- 期末股本：10-Q/10-K 封面「Outstanding as of <日期>」股数（PIT，单位百万股，原文为精确股数，factor=0.000001）；日期不是季末，备注写明。
- 增速类指标（Xbox content and services、Xbox hardware）原文只给 %，作%单位行，kind=Q，factor=1。
- 注意：**Gaming 在 FY26 Q4 起改名 XBOX**（10-K 2026Q2 写 “XBOX (formerly Gaming)”），行名随文件变化。

## 2. Model 指标表
来源缩写：10Q/10K=SEC 文件；ER=Earnings Release；10-Q Note 17/16「Segment Information and Geographic Data」。页码按各季定位。

| id | 中文标签 | 单位 | section | 原文行名 | 首选来源文件类型与位置 | 备注 |
|---|---|---|---|---|---|---|
| grp_rev | 集团收入 | 百万美元 | 损益 | Revenue / Total revenue | 10Q/10K Income Statements；或 ER 损益表 | 单季 Q；Q 列优先于 YTD |
| grp_oi | 集团营业利润 | 百万美元 | 损益 | Operating income | 同上 | |
| grp_ni | 集团净利润 | 百万美元 | 损益 | Net income | 同上 | GAAP；FY26 Q2 含 OpenAI 投资损益（ER 有 non-GAAP，不取） |
| mpc_rev | More Personal Computing 分部收入 | 百万美元 | 分部 | More Personal Computing → Revenue | 10Q/10K Note「Segment Information」；ER 分部表 | **有重述**：FY25 起分部重组，见 §5；2026Q3 起该分部不存在 |
| mpc_oi | More Personal Computing 分部营业利润 | 百万美元 | 分部 | More Personal Computing → Operating income | 同上 | 同上 |
| mpc_margin | MPC 营业利润率 | % | 分部 | calc | ratio(mpc_oi, mpc_rev) | |
| dc_rev | Devices and Consumer 分部收入（2026Q3 起） | 百万美元 | 分部 | Devices and Consumer → Revenue | 10Q 2026Q3 Note 16 | 新分部，含 XBOX、Windows OEM and devices、Search and advertising、M365 consumer 不含（见 §5）；同时取 2025Q3 重述比较值 |
| dc_oi | Devices and Consumer 分部营业利润（2026Q3 起） | 百万美元 | 分部 | Devices and Consumer → Operating income | 同上 | |
| gaming_rev | Gaming / XBOX 收入 | 百万美元 | 分部 | Gaming（FY26 Q4 起 XBOX）in “Revenue, classified by significant product and service offerings” | 10Q/10K Note「Segment Information」产品收入表（Three Months；10-K 为全年） | 绝对额；含 Xbox 硬件 + content and services；2023-10 起含 Activision |
| gaming_yoy | Gaming 收入同比 | % | 分部 | calc | yoy(gaming_rev) | 原文 MD&A 也给（例 “Gaming revenue decreased …%”），以公式为准 |
| xcs_g | Xbox content and services 收入增速 | % | 产品 | Xbox content and services revenue increased/decreased N%（2026Q3 写 XBOX content and services） | ER「business highlights」及 10Q/10K MD&A；ER 的 Selected Product and Service constant currency 表给 Reported %（含括号负数） | 原文只给增速；ER 含固定汇率另列，只取 reported；Activision 并表期原文写 “driven by N points of net impact from Activision” |
| xhw_g | Xbox hardware 收入增速 | % | 产品 | Xbox hardware revenue decreased/increased N% | 10Q/10K MD&A「More Personal Computing」段的 Gaming bullet | 仅 10Q/10K 有，ER 不一定给；2026Q3 写 XBOX hardware |
| act_pts | Activision 并表对 Xbox content and services 增速贡献 | 百分点 | 产品 | “driven by N points of net impact from the Activision acquisition” | ER / 10Q MD&A | 仅 2024Q1–2024Q3 左右（并表后前三个财季）；之后无 |
| shares_out | 期末已发行股份数 | 百万股 | 股本 | Common Stock … shares (封面 Outstanding as of) | 10Q/10K 封面 | PIT，日期晚于季末 |

合计 14 行（含 3 个 calc）。**不收**：Azure、Microsoft Cloud 等非游戏行。

## 3. 产品与官方中文名
| 原名 | 官方中文名（无则原名） | 来源 URL |
|---|---|---|
| Call of Duty: Black Ops 6 | 使命召唤：黑色行动 6 | https://store.steampowered.com/app/4384550/?l=schinese |
| Call of Duty: Black Ops 7 | 使命召唤：黑色行动 7（Steam 国区条目名仍为英文，官方中文名据 DLC 条目） | https://store.steampowered.com/app/3606480/?l=schinese |
| Diablo IV | 暗黑破坏神 IV | https://store.steampowered.com/app/2344520/?l=schinese |
| Forza Horizon 5 | 极限竞速：地平线 5 | https://store.steampowered.com/app/1551360/?l=schinese |
| Indiana Jones and the Great Circle | 夺宝奇兵：古老之圈 | https://store.steampowered.com/app/2677660/?l=schinese |
| Starfield | Starfield（无官方中文名，Steam 国区原名） | https://store.steampowered.com/app/1716740/?l=schinese |
| Avowed | Avowed（原名） | https://store.steampowered.com/app/2457220/?l=schinese |
| Gears of War: Reloaded | Gears of War: Reloaded（原名） | https://store.steampowered.com/app/2523720/?l=schinese |
| South of Midnight | South of Midnight（原名） | https://store.steampowered.com/app/1934570/?l=schinese |
| The Outer Worlds 2 | 天外世界2 | https://store.steampowered.com/app/1449110/?l=schinese |
| Grounded 2 | 禁闭求生2 Grounded 2 | https://store.steampowered.com/app/2661300/?l=schinese |
| DOOM: The Dark Ages | DOOM: The Dark Ages（原名） | https://store.steampowered.com/app/3017860/?l=schinese |
| Halo: Campaign Evolved | Halo: Campaign Evolved（原名） | https://store.steampowered.com/app/2806050/?l=schinese |
| Microsoft Flight Simulator 2024 | Microsoft Flight Simulator 2024（原名） | https://store.steampowered.com/app/2537590/?l=schinese |
| Fable | 神鬼寓言（Steam 国区 2769570） | https://store.steampowered.com/app/2769570/?l=schinese |
| Xbox Game Pass | Xbox Game Pass（品牌；原文 FY26 Q4 起写 XBOX Game Pass） | 原文 |
| Minecraft | 我的世界 | 未验证，抽取时如出现须再核 |
| The Elder Scrolls IV: Oblivion Remastered | 上古卷轴IV：湮灭重制版 | https://store.steampowered.com/app/2623190/?l=schinese |
| NINJA GAIDEN 4 | 忍者龙剑传4 | https://store.steampowered.com/app/2627260/?l=schinese |
| Keeper | Keeper（无官方中文名） | https://store.steampowered.com/app/3043580/?l=schinese |
| Fallout | Fallout（无官方中文名） | https://store.steampowered.com/app/377160/?l=schinese |
| Grand Theft Auto VI | Grand Theft Auto VI（未发售，无官方中文名） | https://www.rockstargames.com/zh/VI |
| Call of Duty: Modern Warfare 4 | 使命召唤：现代战争 4 | https://store.steampowered.com/app/5008910/?l=schinese |
| World of Warcraft | 魔兽世界 | https://wow.blizzard.cn/ |

## 4. 人名与职务
| 正确写法 | 职务 | 转写稿常见错写 | 备注 |
|---|---|---|---|
| Satya Nadella | Chairman and CEO | | |
| Amy Hood | EVP and CFO | | |
| Alice Jolla | Chief Accounting Officer | Alice Jala | 逐字稿 2024Q1 写成 Jala |
| Brett Iversen | VP, Investor Relations（早期季度） | Brett Iverson（逐字稿拼写） | 官方拼写待核，以逐字稿为准 |
| Jonathan Neilson | VP, Investor Relations（2026Q2 起主持） | | |
| Keith Dolliver / Brian DeFoe | Corporate Secretary and Deputy General Counsel | | 仅参会名单 |
| Phil Spencer | CEO, Microsoft Gaming，至 2026-02 退休 | | 本批逐字稿正文基本不出现游戏业务负责人，**游戏分部无专门发言人** |
| Asha Sharma | 2026-02-20 起 CEO, Microsoft Gaming（2026-04-23 起品牌 XBOX，职务 CEO XBOX） | | 来源：微软官方博客（WebSearch 摘要，未在材料内核） |
| Matt Booty | EVP and Chief Content Officer | | 同上 |
| Sarah Bond | Xbox 总裁，已离职 | | 同上 |

## 5. 口径变化与重述
| 生效季度 | 内容 | 影响的指标 |
|---|---|---|
| 2023-10-13（财年 FY24 Q2）起，对应自然 2024Q1 报告 | Activision Blizzard 并表；Xbox content and services 增速大幅受益（10-Q 写 “driven by N points of net impact from the Activision Blizzard acquisition”） | gaming_rev、xcs_g（2024Q1–2024Q3 同比可比性差；约一年后基数并入） |
| 2024Q1（FY24 Q3 10-Q） | “recast certain prior period amounts to conform to the way we internally manage”（收入分类调整） | gaming_rev 的上年同期 |
| 2024Q3（FY25 Q1 10-Q，2024-08 公告，自 FY25 生效） | **分部重组**：Microsoft 365 商业部分全部并入 Productivity and Business Processes；Windows Commercial 等离开 More Personal Computing；FY24 各季分部数据全部 recast | mpc_rev、mpc_oi：2024Q1/2024Q2（原 10-Q/10-K）为**旧口径**，2024Q3 起及各比较期为新口径；务必用 restated_in 保留重述值，同比用同口径 |
| 2024Q3 起 | Gaming 收入表行名「Windows and Devices」等同步变化；10-Q 产品表含「Windows and Devices」 | 无影响 gaming_rev |
| 2026Q2（FY26 Q4，10-K） | **Gaming 改名 XBOX**（“XBOX (formerly Gaming)”）；产品表 XBOX 行；Windows 相关行改名 Windows OEM and devices | 行名；gaming_rev 取 XBOX 行 |
| 2026Q3（FY27 Q1，2026-09 公告） | 分部改为 **Agents and Infra / Devices and Consumer**，MPC 终止；2025Q3 比较期已 recast；XBOX 在 Devices and Consumer；另有 cash flow 重分类 | mpc_*→dc_*；2025Q3 重述值以 restated_in=2026Q3 保存 |
| 2026Q2 | 2026Q2 逐字稿提及 Voluntary Retirement Program 及 XBOX 的 severance、impairment | 当季 mpc_oi/gaming 相关利润；备注，不重述 |

## 6. 材料已知问题
| 季度 | 文件 | 问题 | 处理 |
|---|---|---|---|
| 2024Q1–2026Q3 | 各季 Presentation（.txt） | **纯图片 pptx，无文本**（22/21 页无文本，文本仅 347–381 字）；且多份内容重复（2024Q2=2024Q1、2025Q3=2024Q3 等） | 记为已知问题：不作抽取来源，不抽图片内容；以 ER、10Q/10K、逐字稿为准 |
| 2026Q3 | Presentation/Slides FY27Q1 | 同上，21 页无文本 | 同上 |
| 2026Q3 | Earnings_Release 与 FY27Q1_Press_Release_8K_EX99-1 | 前者开头含大段 XBRL 标签（intake 提示前 6000 字无年份），正文为 10-K/公司介绍式文字，不含当季业绩表；当季 ER 数字在 8K_EX99-1（含 XBOX 增速、分部表） | 2026Q3 抽取以 8K_EX99-1 与 10Q 为准 |
| 2024Q2、2025Q2、2026Q2 | 10K | 只有全年，无 Q4 单季 | 见 §1：ER 的 Q 列或 YTD12 |
| 2026Q3 | Transcript | 文件名为 TranscriptQandAFY27Q1，主持人 Jonathan Neilson | 正常 |
