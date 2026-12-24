# 索尼（Sony Group Corporation，仅游戏分部 G&NS，TSE:6758）

## 1. 基本口径
- 准则 / 币种：IFRS（FY25 起，Financial Services 归入终止经营），日元。
- 报表单位：2024Q1–2026Q2 的 Supplemental 为**百万日元**；2026Q3 的 Supplemental 起改为**十亿日元（一位小数）**。Model 统一单位=**十亿日元**：百万日元源 factor=0.001，十亿日元源 factor=1。同一指标换单位的季度，facts 必须各自写 raw/factor，不要混。
- 财年：截至 3 月；自然季→财年季：自然 2024Q1=FY23 Q4（1–3月），2024Q2=FY24 Q1，2024Q3=FY24 Q2，2024Q4=FY24 Q3，2025Q1=FY24 Q4，2025Q2=FY25 Q1，……，2026Q2=FY26 Q1（4–6月），2026Q3=FY26 Q2（7–9月）。文件名前缀 YYYYQn 与此一致。
- 季度披露方式：**Supplemental Materials 给的是单季（3 个月）列 Q1/Q2/Q3/Q4 + FY**（已确认：G&NS 分项表、分部损益表、PS5 出货量表均为单季）。Consolidated Financial Report（决算短信）是累计口径（Q2=半年），不作首选。
- Q4 数字来源：Supplemental 直接有 Q4 单季列（含 FY），不需要全年减前三季。
- 期末股本：2024-10-01 五合一拆股，股本从 Consolidated Financial Report 第 1–3 页「Number of issued shares / treasury stock」取（PIT，单位需写明百万股）；拆股前后股数口径差 5 倍，2024Q3 之前的股本需乘 5 或不抽。
- 2026Q2 无 Supplemental 文件，只有 Financial_Results(6-K，百万日元)、Presentation（十亿日元）、Transcript。该季 G&NS 分项只有 6-K 的「Sales: Digital Software and Add-on Content / Network Services / Hardware and Others」三项（外部客户口径），Hardware/Physical 等细分与 PS5 出货、MAU 需到 2026Q3 Supplemental 的 FY26 Q1 列取（该文件含 Q1+Q2 两季，十亿日元，一位小数）。
- 集团口径：FY25 Q1（2025Q2）起披露为**继续经营**（不含金融）。2025Q2 前的集团数在原报告含金融；Supplemental 另有「Cons. Total excl. Financial」行（2024Q3 起可见）。集团指标统一用「Total / Cons. Total excl. Financial」，见 §5。

## 2. Model 指标表
单位栏「十亿日元」= Model 单位。「首选来源」：S=Supplemental Materials（页码因季而异，用 find 搜行名），C=Consolidated Financial Report/Financial Results(6-K)，P=Presentation。

| id | 中文标签 | 单位 | section | 原文行名 | 首选来源文件类型与位置 | 备注 |
|---|---|---|---|---|---|---|
| grp_rev | 集团销售额（不含金融） | 十亿日元 | 损益 | Total / Cons. Total excl. Financial → Sales | S「Sales, Operating Income … by segment」(p4) Total/Cons. Total excl. Financial 行 Q 列 | 2025Q2 起为继续经营；之前取 excl. Financial 行；不要取含 Financial Services revenue 的合计 |
| grp_oi | 集团营业利润 | 十亿日元 | 损益 | Total → OI（FY25 Q1 起「OI (before tariff impact)/(after tariff impact)」两行，取实际值所在行） | 同上 p4 | 2025Q2–2025Q4 FY24 列为 before tariff，FY25 列为 after；以有数值的行为准 |
| grp_ni | 归母净利润 | 十亿日元 | 损益 | Net income attributable to Sony Group Corporation's stockholders | S「Reconciliation Table for Adjusted EBITDA」(p9–10) Q 列；或 P 首页 | 继续经营口径（2025Q2 起）；十亿日元一位小数（2024 年 S 为百万日元时 EBITDA 表仍是十亿） |
| grp_oi_margin | 集团营业利润率 | % | 损益 | calc | ratio(grp_oi, grp_rev) | |
| gns_rev | G&NS 销售额（分部总额） | 十亿日元 | 分部 | G&NS → Sales | S p4 分部表 Q 列 | 含对其他分部销售；等于 G&NS 分项表 Segment Total Sales |
| gns_oi | G&NS 营业利润 | 十亿日元 | 分部 | G&NS → OI | S p4 | |
| gns_oi_margin | G&NS 营业利润率 | % | 分部 | calc | ratio(gns_oi, gns_rev) | |
| gns_rev_yoy | G&NS 销售额同比 | % | 分部 | calc | yoy(gns_rev) | |
| gns_hw | 硬件 | 十亿日元 | 分部 | Hardware | S「Game & Network Services segment sales breakdown」(约 p10–12，英文 only 页) Q 列 | 含 PS4/PS5 主机 |
| gns_game_sw | 游戏软件 | 十亿日元 | 分部 | Game Software | 同上 | = Physical+Digital+Add-on+Other Software |
| gns_phys | 　实体软件 | 十亿日元 | 分部 | Physical Software | 同上 | 含第三方版税与捆绑软件 |
| gns_digital | 　数字软件 | 十亿日元 | 分部 | Digital Software | 同上 | PS Store 整包下载，总额法 |
| gns_addon | 　附加内容 | 十亿日元 | 分部 | Add-on Content | 同上 | |
| gns_othersw | 　其他软件 | 十亿日元 | 分部 | Other Software | 同上 | 非 PS 主机平台的第一方销售；FY23 Q1 起新设，FY22 值已回溯 |
| gns_net | 网络服务 | 十亿日元 | 分部 | Network Services | 同上 | PlayStation Plus + 广告，不含软件 |
| gns_other | 其他 | 十亿日元 | 分部 | Others | 同上 | 主要外设（PS VR 等） |
| gns_ext_dsac | 外部客户：数字软件与附加内容合计 | 十亿日元 | 分部 | Digital Software and Add-on Content | S「Sales to customers by product category」(p5) 或 6-K 的分部销售表 | 外部客户口径，与 gns_digital+gns_addon 对账（含/不含 Other Software 的差异需在备注核对） |
| gns_ext_hw | 外部客户：硬件及其他 | 十亿日元 | 分部 | Hardware and Others | 同上 | |
| gns_ext_total | 外部客户：G&NS 合计 | 十亿日元 | 分部 | G&NS（product category 表） | 同上 | 小于 gns_rev（不含内部销售） |
| ps5_units | PS5 出货量（单季） | 百万台 | 运营KPI | PlayStation®5 hardware | S「PlayStation®5 hardware and software unit sales」Q 列 | 出货（sell-in）口径；FY25 Q2/Q3 原披露 3.9/8.0 后更正为 4.0/7.9，取 2026Q1 Supplemental 之后的更正值并记 restated_in |
| ps5_cum_sellin | PS5 累计出货（财年末） | 百万台 | 运营KPI | Cumulative sell-in units of PlayStation®5 hardware | S 2026Q3 起（as of March 31 各年）PIT | 旧版为 sell-through 里程碑表（10.0/30.0/40.0/50.0 百万台，仅事件日期），不是季度序列，不开行 |
| sw_units | 全游戏软件销量（单季） | 百万套 | 运营KPI | Full game software (PlayStation®4/PlayStation®5) | 同 ps5 表 | 含捆绑软件，全区域 |
| fp_units | 第一方软件销量（单季） | 百万套 | 运营KPI | First party titles | 同上 | |
| fp_share | 第一方占比 | % | 运营KPI | calc | ratio(fp_units, sw_units) | 原文未直接给，公式计算 |
| dl_ratio | 全游戏软件数字下载占比 | % | 运营KPI | Full game software digital download ratio | 同上 | 原文整数%；Q 列 |
| mau | 月活账户（季末，PlayStation Network/PlayStation） | 百万 | 运营KPI | Monthly Active Users | S「Number of Monthly Active Users on PlayStation™Network」PIT | 2026Q3 起标题改为 PlayStation Monthly Active Users；可能事后更新；整数 |
| ps_plus | PlayStation Plus 订阅数 | 百万 | 运营KPI | PlayStation®Plus | 仅 2024Q1 Supplemental 有 FY22 Q1–Q4 | 之后不再披露，**不开行**（或仅作历史备注）；MAU 为替代 |
| fp_title_cum | 第一方旗舰作累计销量 | 百万套 | 产品 | Cumulative sell-through units of selected first party software titles | S p13（或 p12）表，PIT | 事件型数据（带“截至日期”），放 info.json 的「产品数据」，不开行 |
| shares_out | 期末已发行股份数（含库存股前） | 百万股 | 股本 | Total number of issued shares at the end of the period | C 首页 (3) Number of issued shares | 需另取库存股；拆股口径见 §1 |

合计：约 30 行（含 6 个 calc）。

## 3. 产品与官方中文名
| 原名 | 官方中文名（无则原名） | 来源 URL |
|---|---|---|
| Ghost of Yōtei | 羊蹄山之魂 | https://www.playstation.com/zh-hans-hk/games/ghost-of-yotei/ （PS 港区简中页标题） |
| Marvel's Wolverine | 漫威金刚狼 | https://www.jp.playstation.com/zh-hans-hk/ps5/games |
| SAROS | SAROS（官方保留英文） | 同上 |
| Marathon | 失落星船：马拉松 | https://store.steampowered.com/app/3065800/?l=schinese |
| Death Stranding 2: On the Beach | 死亡搁浅2 | https://store.steampowered.com/app/3280350/?l=schinese |
| Helldivers 2 | HELLDIVERS™ 绝地潜兵2 | https://store.steampowered.com/app/553850/?l=schinese |
| ASTRO BOT | 宇宙机器人 | https://jp.playstation.com/zh-hans-hk/games/astro-bot |
| Horizon Zero Dawn Remastered | 地平线 零之曙光 重制版 | https://store.steampowered.com/app/2561580/?l=schinese |
| Horizon Forbidden West | 地平线 西之绝境 | https://store.steampowered.com/app/2420110/?l=schinese |
| Ghost of Tsushima | Ghost of Tsushima 导演剪辑版（Steam 国区名中英混排） | https://store.steampowered.com/app/2215430/?l=schinese |
| Marvel's Spider-Man 2 | Marvel's Spider-Man 2（Steam 国区无中文名） | https://store.steampowered.com/app/2651280/?l=schinese |
| God of War Ragnarök | God of War Ragnarök（Steam 国区无中文名） | https://store.steampowered.com/app/2322010/?l=schinese |
| Gran Turismo 7 | 跑车浪漫旅 7（PS 港区简中页，国服名未核） | https://www.jp.playstation.com/zh-hans-hk/ps5/games |
| PlayStation Plus | PlayStation Plus（PS Plus） | — |
| Concord | 星鸣特攻 | https://store.steampowered.com/app/2443720/?l=schinese |
| Destiny 2 | 命运2 | https://store.steampowered.com/app/1085660/?l=schinese |
| Destiny 2: The Final Shape | 命运2：终焉之形 | https://store.steampowered.com/app/1085660/?l=schinese |
| Grand Theft Auto VI | Grand Theft Auto VI（未发售，无官方中文名） | Steam 国区搜索无条目（2026-12-24） |
| MLB The Show | MLB The Show（Steam 国区未上架，无官方中文名） | Steam 国区搜索无条目（2026-12-24） |
| MARVEL Tōkon: Fighting Souls | 漫威斗魂 | https://store.steampowered.com/app/3787240/?l=schinese |
| God of War Laufey | God of War Laufey（无官方中文名） | https://www.playstation.com/zh-hans-hk/games/god-of-war-laufey/ |
| Spider-Man: Brand New Day | Spider-Man: Brand New Day（电影，未查到官方中文名来源） | 中文维基译名非官方，未采用 |

## 4. 人名与职务
| 正确写法 | 职务 | 转写稿常见错写 | 备注 |
|---|---|---|---|
| Hiroki Totoki（十时裕树） | 2025-04-01 起 President & CEO（2024Q4 逐字稿宣布）；此前 President, COO & CFO | Todoki | 职务以各季逐字稿开头为准，未逐季核对 |
| Kenichiro Yoshida（吉田宪一郎） | Chairman & CEO，至 2025-03 | | |
| Lin Tao（陶琳） | Corporate Executive Officer, CFO（2025-04 起），主讲财务 | | |
| Hideaki Nishino | SIE（Sony Interactive Entertainment）负责人，2024 年新领导层（2024Q1 Q&A 提及）；具体头衔待抽取代理核原文 | | |
| Hermen Hulst | SIE 新领导层成员（2024Q1 Q&A 提及），PlayStation Studios 方向；头衔待核 | | |
| Shunsuke Shinchi | IR 部总经理（联系人） | | 仅 Consolidated Report 出现 |
| Ishii / Okada | 司会（MC，公关部） | | 非业务人员，不作说话人 |

## 5. 口径变化与重述
| 生效季度 | 内容 | 影响的指标 |
|---|---|---|
| 2024Q1（FY23 Q4 报告） | 2024Q1 Supplemental 首现 IFRS17 重述 FY22；FY23 Q1 起「其他软件」从 Others 重分类入 Game Software | gns_game_sw、gns_other、gns_othersw 的 FY22/23 对比 |
| 2024Q4（FY24 Q3） | 2024-10-01 五合一拆股 | shares_out、每股类（本档案不收 EPS） |
| 2025Q1（FY24 Q4）起 | Supplemental 注明 FY25 起金融业务将作为终止经营，FY24 比较期将按继续经营重述 | grp_rev/grp_oi/grp_ni |
| 2025Q2（FY25 Q1） | Financial Services 正式列为终止经营，集团口径=继续经营；FY24 各季在 2025Q2 起的 Supplemental 中为重述值，原报告值含金融 | 集团三项；用「restated_in」存两套；G&NS 数不受影响 |
| 2025Q4（自然季，2025-10-01 起） | 2025-10-01 Sony Financial Group 部分分拆（Spin-off）完成并另行上市 | 集团口径永久为不含金融 |
| 2026Q1 | Supplemental 注明 PS5 FY25 Q2/Q3 出货量更正（3.9→4.0、8.0→7.9） | ps5_units |
| 2026Q3 | Supplemental 单位由百万日元改为十亿日元；MAU 表名变化；新增 Cumulative sell-in 表；FY26 起预测栏 July/November FCT | 所有 gns_* 单位 factor；PS5 累计 |
| 2026Q1（FY25 Q4 报告） | Presentation 提及 Bungie 相关资产减值（除商誉外），属非经常性损益 | gns_oi 当季（备注，不改口径） |

## 6. 材料已知问题
| 季度 | 文件 | 问题 | 处理 |
|---|---|---|---|
| intake flags | work/intake/sony.json | flags 为空，无自动发现问题 | — |
| 2026Q2 | 无 Supplemental；Sony_Financial_Results 是 6-K 包装 | G&NS 细分与 KPI 不全 | 细分从 2026Q3 Supplemental 的 FY26 Q1 列取，quote 文件写 2026Q3 但 q 填 2026Q2 |
| 2024Q2/2024Q4/2025Q1/2025Q2/2026Q3 | transcript 有 _2 两份 | 一份为官方 Q&A 摘要（英文 Summary），一份为 earningscall.biz 全文 | 信息抽取两份都看；人名以 _2 全文为准 |
| 全部 | Supplemental 页码 | 各季页码不同（G&NS 页 10–12） | 用 find 搜「sales breakdown」定位，页码按实际 |
| 2024Q3–2025Q2 | Supplemental p4 | 分部表另有 Adjusted OIBDA 行，2025Q2 后取消 | 不开 OIBDA 行 |
