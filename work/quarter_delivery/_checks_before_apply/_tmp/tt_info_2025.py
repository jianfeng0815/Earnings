import json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
OUT = pathlib.Path(r"D:\Claude-Workspace\Earnings\work\extract\taketwo\parts")
K1 = "2025Q1_earnings_Take-Two_10K.txt"
T2, T3, T4 = ("2025Q2_transcript_Take-Two_Transcript.txt", "2025Q3_transcript_Take-Two_Transcript.txt",
              "2025Q4_transcript_Take-Two_Transcript.txt")
P4 = "2025Q4_presentation_Take-Two_Presentation.txt"
ZEL, LAI = "Strauss Zelnick（董事长兼CEO）", "Lainie Goldstein（CFO）"

def it(q, type_, product, text, date, file="", page=0, quote="", speaker="", basis=None):
    d = {"q": q, "type": type_, "product": product, "text": text, "speaker": speaker, "date": date}
    if basis is not None:
        d["basis"] = basis
    else:
        d.update(file=file, page=page, quote=quote)
    return d

Q = {}
# ---------------- 2025Q1 (FY25 Q4; 10-K only, presentation image-only, no valid transcript) -------------
q = "2025Q1"
Q[q] = [
 it(q, "产品数据", "Grand Theft Auto", "《GTA》系列累计出货超4.45亿套（10-K披露）", "2025-05", K1, 15,
    "Grand Theft Auto series, which is the interactive entertainment industry's most iconic and critically acclaimed brand and has sold-in over 445 million units worldwide"),
 it(q, "产品数据", "Match Factory!", "FY25《Match Factory!》净收入同比增2.371亿美元、《Toon Blast》增8420万，GTA系列减7330万", "2025-03", K1, 21,
    "an increase in net revenue of $237.1 from Match Factory! , which released in November 2023; $127.2 from our Sid Meier's Civilization franchise, the latest installment of which, Civilization VII , released in February 2025; and $84.2 from Toon Blast . These increases were partially offset by a decrease in net revenue of $73.3 from our Grand Theft Auto franchise."),
 it(q, "新品管线", "Grand Theft Auto VI", "《Grand Theft Auto VI》由原定2025年秋季推迟至2026年5月26日（落入FY27），第二支预告2025年5月发布", "2025-05", K1, 15,
    "announced that Grand Theft Auto VI , which was expected to launch in Fall of Calendar 2025, is now planned for release on May 26, 2026, during our fiscal year 2027. The label released its first trailer for the title in December 2023 and the second in May 2025"),
 it(q, "新品管线", "席德·梅尔的文明VII", "《席德·梅尔的文明VII》2月发售，带动文明系列FY25净收入同比增1.272亿美元", "2025-02", K1, 21,
    "$127.2 from our Sid Meier's Civilization franchise, the latest installment of which, Civilization VII , released in February 2025"),
 it(q, "战略指引", "", "10-K：2024年降本计划（砍在研项目、精简组织）截至2025年3月底基本完成，不再新增举措，FY26仅有少量后续费用", "2025-05", K1, 36,
    "We have implemented a cost reduction program to identify efficiencies across our business (the \"2024 Plan\"), which includes eliminating several projects in development and streamlining our organizational structure. The 2024 Plan was largely completed as of March 31, 2025, and we do not anticipate any additional actions from this plan. Immaterial, additional costs relating to certain actions may be incurred during the fiscal year ending 2026."),
 it(q, "分析", "NBA 2K", "Q4单季RCS增14%远超+3%指引：《NBA 2K》增42%，《GTA Online》与手游均中个位数增长", "2025-03",
    basis="Q4 FY25 演示稿 p4（图片版，人工看图）：Net Bookings 15.82亿（指引14.8–15.8亿，顶端）；RCS +14% vs 指引+3%；NBA 2K grew 42%，GTA Online、Mobile 均 increased mid single digits；p6：FY25 RCS +7%（NBA 2K high-teens、手游中个位数、GTA Online 小幅下滑）"),
 it(q, "分析", "Grand Theft Auto VI", "《Grand Theft Auto VI》移出FY26后，FY26净预订指引59–60亿美元、RCS持平（手游与《GTA Online》下滑），创纪录目标押后至FY27", "2025-05",
    basis="10-K p15：GTA VI 由 2025 秋季改为 2026-05-26（FY27）；FY26 演示稿 p10（图片版，人工看图）：FY26 Net Bookings $5,900–6,000（中值+5%），RCS Flat YOY（NBA 2K 高个位数增长，Mobile 与 GTA Online 下滑），'As we bring our exciting lineup to market, including Grand Theft Auto VI in Fiscal 2027, we expect to achieve record levels of Net Bookings'"),
]

# ---------------- 2025Q2 (FY26 Q1, call 2025-08-07) -------------
q = "2025Q2"
Q[q] = [
 it(q, "产品数据", "NBA 2K25", "《NBA 2K25》累计出货超1150万套；DAU与MyCareer模式DAU均同比增30%，带动RCS增48%", "2025-08", T2, 0,
    "To date, the title has sold in over 11.5 million units, and engagement grew significantly -over-year, with daily active users, and my career daily active users, each up 30%, which helped drive 48% growth in recurring consumer spending."),
 it(q, "产品数据", "Toon Blast", "《Toon Blast》同比增22%（两年近75%），《Match Factory!》净预订创纪录、增33%；《Color Block Jam》成Rollic史上流水最高作品", "2025-06", T2, 0,
    "Toonblast, grew 22% over last year and nearly 75% on a two-year basis, driven by the seasonal collection feature that provided a new avenue of engagement for the game's millions of active players. Match Factory, another hit title from Peak, achieved record net bookings as the title grew 33% over last year. Players experienced new features such as the Treasure Cave event, as well as new levels. Rolloc's newest hit, Color Block Jam, maintained its positive momentum and has become the highest grossing title in the studio's history."),
 it(q, "产品数据", "侠盗猎车手V", "《侠盗猎车手V》累计出货超2.15亿套；《Grand Theft Auto VI》预告2带动《GTA Online》新玩家账户同比增超50%", "2025-08", T2, 0,
    "Grand Theft Auto V has sold in over 215 million units worldwide. During the quarter, engagement for Grand Theft Auto Online benefited from the record-setting launch of Grand Theft Auto VI Trailer 2 and the successful release of the Moneyfront Summer Content Pack, which culminated in higher than expected recurring consumer spending growth. We're pleased that new player accounts for GTA Online grew over 50% -over-year."),
 it(q, "新品管线", "NBA 2K26", "《NBA 2K26》9月5日发售、系列首登Switch 2；《无主之地4》9月12日发售，10月登Switch 2", "2025-08", T2, 0,
    "On September 5th, 2K and Visual Concepts will release NBA 2K26, which promises to once again raise the bar for our top-selling basketball experience. The title will be available on Early Access on August 29th and will be the first game from our series to launch on Nintendo Switch 2, offering the complete Gen 9 experience for the platform. With all new pro-play features, players on Gen 9 will experience our immersive technology like never before, including revamped size-ups and fast-paced dynamic movements. Fans can build a transcendent My Player as they strive to reach the pinnacle of NBA stardom in a reimagined My Career journey and team up with friends to battle rival squads in a fresh and more optimized city. NBA 2K26 as My Team will put past and present legends to test in new single and multiplayer modes while also offering 30 unique storylines to win a championship. More details on NBA 2K26 will be shared in the coming weeks. On September 12th, 2K and Gearbox Software will launch Borderlands 4, the eagerly anticipated next entry in our iconic looter shooter franchise. Recently, global press and content creators played the game for the first time and response was extremely positive, with some calling it the best in the series. In June, our team hosted the first ever Borderlands Fan Fest where attendees played a demo of Borderlands 4 and generated over 600,000 hours of streams and videos. With the title launching on Nintendo Switch 2 in October"),
 it(q, "战略指引", "", "Lainie Goldstein（CFO）：全年RCS预期由持平上调至约4%，假设《NBA 2K》中双位数增长、手游低个位数增长、《GTA Online》下滑", "2025-08", T2, 0,
    "We now expect recurrent consumer spending to grow approximately 4%, which is revised upward from our prior forecast of flat, representing 76% of net bookings. We expect NBA 2K to grow mid-teens, mobile to grow low single digits, and Grand Theft Auto Online to decline.", LAI),
 it(q, "业绩会问答", "", "问手游Q1增低双位数为何指引放缓；Lainie Goldstein（CFO）：老产品仍预计回落，超/混合休闲按以往生命周期曲线保守预测", "2025-08", T2, 0,
    "But we do see some mature titles that have achieved outstanding results on a multi-year basis. And given the age of these titles, we really still expect moderation, even though we haven't really seen it over the course of the fiscal year. And we also have some hyper and hybrid casual titles that have performed really well. And when we forecast for those titles, we're looking at the life cycle on the south curve of prior hyper and hybrid casual titles.", LAI),
 it(q, "业绩会问答", "无主之地4", "问《无主之地4》为何定价70美元而非80；Strauss Zelnick（CEO）：要让价值超过售价，首发高价、随后降价的可变定价仍是常态", "2025-08", T2, 0,
    "We believe that any consumer experiences the intersection of the thing itself and what you paid for the thing. So our goal is to vastly exceed expectations. We wanna put out the best entertainment on earth, and we wanna deliver more value than what we charge for. And we think we've generally speaking gotten that right. Variable pricing has been the nature of this industry forever. Most frontline releases will go out at a higher price or sometimes with special editions, and then over time, usually the price is discounted to optimize for the largest possible market.", ZEL),
 it(q, "分析", "Color Block Jam", "本季超指引主要靠《Color Block Jam》与《NBA 2K》系列：10-Q称两者净收入分别同比增7600万、7280万美元", "2025-06",
    basis="10-Q p14：Net Bookings 1,423.1（指引 1,250–1,300），增量主要来自 NBA 2K 与 Color Block Jam；p15：净收入 +$76.0 Color Block Jam、+$72.8 NBA 2K；演示稿 p4：RCS +17%（NBA 2K +48%、手游低双位数、GTA Online 低个位数增长）"),
]

# ---------------- 2025Q3 (FY26 Q2, call 2025-11-06) -------------
q = "2025Q3"
Q[q] = [
 it(q, "产品数据", "NBA 2K26", "《NBA 2K26》累计出货超500万套（较前作双位数增长）、ASP创新高；DAU、MyCareer模式DAU分别增近30%、近40%，RCS增45%", "2025-11", T3, 0,
    "To date, the title has sold in over 5 million units, representing a double-digit increase over NBA 2K25, and with average selling prices reaching an all-time high, led by higher sales on premium editions. We were pleased to see daily active users and my career daily active users grow nearly 30% and nearly 40% respectively, which contributed to recurrent consumer spending growth of 45%."),
 it(q, "产品数据", "Toon Blast", "《Toon Blast》同比增26%（两年约90%），《Match Factory!》净预订创纪录、增20%；《CSR》系列累计内购达10亿美元", "2025-09", T3, 0,
    "Toon Blast, grew 26% year-over-year and approximately 90% over the past two years, driven by new gameplay elements and metagame features, such as card collection. Match Factory, another hit title from Peak, achieved record net bookings and grew 20% over last year. Players responded positively to innovative new features, including a Super Ball power-up, which increased engagement and monetization within the game. Rollick's hit title, Color Block Jam, continues to engage and grow its audience with new features and levels, and remains the highest-grossing title in the studio's history. In addition, Rollick surpassed 3.8 billion lifetime downloads and achieved a new net bookings record for the quarter. The CSR franchise achieved $1 billion in lifetime in-game spending"),
 it(q, "产品数据", "侠盗猎车手V", "《侠盗猎车手V》累计出货超2.2亿套；GTA+会员数同比增超20%", "2025-11", T3, 0,
    "Grand Theft Auto V continues to grow its audience, and to date, the title has sold in more than 220 million units worldwide, Players remained deeply engaged with Grand Theft Auto Online, which added holiday-themed jobs and rewards, as well as new vehicles, community events, and outfits. GTA Plus continued to increase its membership, achieving over 20% growth year-over-year."),
 it(q, "新品管线", "Grand Theft Auto VI", "《Grand Theft Auto VI》由2026年5月26日再延至11月19日，Zelnick称为让团队有更多时间打磨到玩家期待的水准", "2025-11", T3, 0,
    "Rockstar Games has announced that Grand Theft Auto 6 will now be released on November 19th, 2026, giving the team some additional time to finish the game with a high level of polish players expect and deserve.", ZEL),
 it(q, "新品管线", "无主之地4", "《无主之地4》首周末Steam同时在线人数创系列纪录；《四海兄弟：故乡》销售很快超出公司内部预期", "2025-09", T3, 0,
    "2K and Gearbox Software launched Borderlands 4, the latest offering in our beloved looter-shooter franchise. The game received high critical praise, with many reviewers calling it the best Borderlands yet. The series' highly active community eagerly welcomed the title, and during its opening weekend, it reached the largest concurrent player count on Steam in franchise history. Borderlands 4 also dominated YouTube with 300 million views and earned the number one spot on Twitch during its launch, underscoring the franchise's enduring mass appeal. While we experienced some challenges with optimization of performance on PC, Gearbox has been addressing these issues and releasing updates to improve gameplay. We're confident that Borderlands 4 will achieve strong unit sales over its lifetime. We're immensely proud of Gearbox and look forward to robust post-launch content offerings that will support the game in a month's head. 2K and Hangar 13 released Mafia the Old Country, the first new entry in our popular organized crime franchise in nearly a decade, which earned vast praise from critics and consumers alike. The title quickly surpassed our internal expectations"),
 it(q, "战略指引", "", "Lainie Goldstein（CFO）：全年RCS预期由4%上调至约11%：假设《NBA 2K》增20%区间中段、手游约10%、《GTA Online》仍下滑", "2025-11", T3, 0,
    "We now expect recurring consumer spending to grow approximately 11%, representing 77% of net bookings. This growth percentage is more than double our prior forecast of 4%, driven by NBA 2K and higher expectations for several mobile titles. Our revised recurring consumer spending forecast assumes that NBA 2K now grows in the mid-20% range, mobile now increases approximately 10%, and Grand Theft Auto Online declines, which is unchanged from our prior forecasts.", LAI),
 it(q, "业绩会问答", "无主之地4", "问《无主之地4》PC优化问题对首发的影响；Strauss Zelnick（CEO）：首发偏软、有可改进处，长期销量仍会扎实，经济回报符合预期", "2025-11", T3, 0,
    "The release was a bit softer than we would have liked for the reasons that you said. Gearbox has been addressing the PC challenges, and I think in retrospect we feel that there are things that we could have done better, that we intend to do better in the future. In the fullness of time, we think the unit sales on this title will be very solid, and the economic results will be in line with our expectations.", ZEL),
 it(q, "分析", "无主之地4", "本季净收入增量来自新作与NBA 2K：10-Q称《无主之地》系列、《NBA 2K》、《四海兄弟》系列分别同比增1.487亿、1.279亿、5590万美元", "2025-09",
    basis="10-Q p16：三个月净收入 +$420.7，其中 Borderlands +$148.7、NBA 2K +$127.9、Color Block Jam +$72.8、Mafia +$55.9；演示稿 p4：Net Bookings 19.61亿（指引17–17.5亿），NBA 2K、Mafia 与手游超预期，抵消《无主之地4》首发偏软；RCS +20%（NBA 2K +45%、手游中双位数、GTA Online 下滑）"),
]

# ---------------- 2025Q4 (FY26 Q3, call 2026-02) -------------
q = "2025Q4"
Q[q] = [
 it(q, "产品数据", "Toon Blast", "手游本季同比增19%：《Toon Blast》增43%、《Match Factory!》增17%、《Empires & Puzzles》增11%", "2026-02", T4, 0,
    "Our mobile business is up 19% year over year. Toon Blast was up 43%, Match Factory 17%. Empires and Puzzles 11, Words with Friends 6, and Colorblock Jam is a huge hit for Rollick.", ZEL),
 it(q, "产品数据", "GTA Online", "本季RCS增23%（指引+8%）：《NBA 2K》增30%，《GTA Online》增27%", "2025-12", P4, 4,
    "RCS rose 23% for the period, which strongly outperformed our guidance: o NBA 2K grew 30%; o Grand Theft Auto Online rose 27%; and o Mobile increased 19%"),
 it(q, "产品数据", "侠盗猎车手V", "《侠盗猎车手V》累计出货达2.25亿套；Zelnick称《Grand Theft Auto VI》临近反而推高了现有GTA作品的参与度", "2026-02", T4, 0,
    "And I think the contrary is true. The anticipation is yielding even more engagement with GTA. GTA 5, of course, is now sold in 225 million units.", ZEL),
 it(q, "战略指引", "", "全年RCS预期由11%上调至17%，因Q3超预期：《NBA 2K》增37%、手游增13%，《GTA Online》由下滑改为小幅增长", "2026-02", P4, 8,
    "Reflects Q3 outperformance and higher expectations for several of our key titles in Q4 • We now expect RCS to grow 17%, assuming: o NBA 2K grows 37%; o Mobile grows 13%; and o Grand Theft Auto Online increases slightly"),
 it(q, "战略指引", "", "Strauss Zelnick（CEO）：手游直销占比已相当可观，监管环境转为有利，第三方渠道抽成将继续下降并直接增厚利润", "2026-02", T4, 0,
    "It's meaningful. We haven't actually given a number. The environment for direct-to-consumer is improving. It has been a big strategy since we acquired Zynga. You may recall, we talked about the synergies that we would find on the revenue side. I said in calls right after the acquisition that we thought the potential for direct-to-consumer could be seen as a revenue synergy, because that effectively what happens is we actually capture a higher share of those revenues and enhance our margins. The recent regulatory environment has become much more favorable. And we also predicted that, and I do think we're going to continue to see third-party take rates decline, which will drop to the bottom line.", ZEL),
 it(q, "业绩会问答", "", "问AI担忧压低游戏股；Strauss Zelnick（CEO）：公司已有数百个生成式AI试点（含工作室），正带来提效降本，让创作者专注创意", "2026-02", T4, 0,
    "As it happens now, we're actively embracing generative AI. We have hundreds of pilots and implementations across our company. including with our studios. And we are seeing opportunities to drive efficiencies, reduce costs, and create the opportunity to do what digital technology has always allowed, which is the mundane tasks become easier and less relevant, which frees up our creators to do the more interesting tasks of making superb entertainment.", ZEL),
 it(q, "业绩会问答", "Grand Theft Auto VI", "问《Grand Theft Auto VI》次年能否再增长；Lainie Goldstein（CFO）：FY27靠发行排期增长并建新基数，5月给FY27指引，不给更远期", "2026-02", T4, 0,
    "What we have been saying is that we expect that our release schedule is going to drive sequential growth next year. And then that will bring us to establish a new baseline for our business going forward. So we haven't really been talking about detailed guidance beyond fiscal year 26. And now in our May earnings call, we'll give our guidance for fiscal year 27. And we're not planning on providing detailed guidance for any years beyond that at this time", LAI),
 it(q, "分析", "NBA 2K", "本季无新作，10-Q称《NBA 2K》《Color Block Jam》《GTA》《Toon Blast》净收入同比增1.119亿、5150万、4380万、4240万美元", "2025-12",
    basis="10-Q p17：三个月净收入 +$339.2，NBA 2K +$111.9、Color Block Jam +$51.5、GTA +$43.8、Toon Blast! +$42.4、RDR +$30.8；演示稿 p4：Net Bookings 17.57亿（指引15.5–16亿），RCS +23%（NBA 2K +30%、GTA Online +27%、手游 +19%）；本季无新作首发"),
]

for q, items in Q.items():
    (OUT / f"info_{q}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    for x in items:
        print(q, x["type"], len(x["text"]), x["text"])
