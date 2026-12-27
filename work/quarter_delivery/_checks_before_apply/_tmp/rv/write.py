import json
U={"info_total":86,"info_checked":86,
 "reverified_items":[12,13,20,23,25,30,31,53,61,76,77,79,80,85],
 "name_check":"全部86条text/product/basis的作品名逐一核对",
 "resolved":17,"unresolved":[],
 "issues":[
  {"ref":"info#1,#8,#15,#22,#26,#30（text）；#8,#22,#26（product）","kind":"text",
   "detail":"“不羁联盟”（XDefiant）查无官方简体中文名：Steam国区无此游戏（只在Ubisoft Connect上过），育碧国区商店store.ubisoft.com/cn和ubisoft.com.cn也都没有收录。",
   "fix":"统一改为原名《XDefiant》"},
  {"ref":"info#65,#72,#77（text）；#72（product）","kind":"text",
   "detail":"查无“无敌少侠：守护地球”这个官方名。Google Play国区标题是英文“Invincible: Guarding the Globe”；育碧写的中文简介称它为《无敌：守护地球》，“无敌少侠”只用来指剧集。Steam国区和App Store国区都没有上架。",
   "fix":"改为原名《Invincible: Guarding the Globe》（如果认可育碧商店简介，也可以用《无敌：守护地球》，但不能用“无敌少侠：守护地球”）"},
  {"ref":"info#1（text+product）","kind":"text",
   "detail":"“全境封锁：心脏地带”（The Division Heartland，已取消）查无官方简体中文名：Steam国区和育碧国区商店都没有。",
   "fix":"改为《The Division Heartland》"},
  {"ref":"info#10,#42,#51,#57,#65,#81（text）；#10,#13,#57,#65,#81（product）","kind":"text",
   "detail":"“彩虹六号 手游”是自拟名。育碧官方只有繁中名《虹彩六號 M》（ubisoft.com/zh-tw），没有简体官方名，Steam国区、App Store国区、育碧国区商店都没有。按“查不到改原名”的规则处理（修复记录里写了“未改”）。",
   "fix":"改为《Rainbow Six Mobile》"},
  {"ref":"info#51,#58（text+product）","kind":"text",
   "detail":"“波斯王子：时之沙 重制版”查无官方简体中文名。育碧国区商店里时之沙原作也只用英文名“PRINCE OF PERSIA: SANDS OF TIME”，Steam国区的13600也是英文名。",
   "fix":"改为《Prince of Persia: The Sands of Time Remake》"}
 ],
 "name_confirmed":{
  "全境封锁：曙光":"Google Play国区，育碧写的更新说明“《全境封锁：曙光》The Winter Blossom 版本”；繁中为《全境封鎖：曙光》",
  "碧海黑帆":"Steam 2853730","纪元117：罗马和平":"Steam 3274580","极限国度":"Steam 2290180",
  "星球大战：亡命之徒":"store.ubisoft.com/cn（Steam国区只显示英文名）","刺客信条：奥德赛":"store.ubisoft.com/cn（Steam国区只显示英文名）",
  "阿凡达：潘多拉边境":"store.ubisoft.com/cn、Steam DLC名","彩虹六号：围攻":"Steam 359550","彩虹六号：围攻X":"Steam 359550购买项《彩虹六号：围攻X》- 免费版",
  "刺客信条：影/幻景/英灵殿/黑旗 记忆重置":"Steam 3159330/3035570/2208920/3751950","淡路之爪":"Steam 3362550",
  "雷曼：传奇再叙":"Steam 4084710","彩虹六号：战术行动":"Steam 3621390","魔法门之英雄无敌III 重制版":"Steam 3809850",
  "幽灵行动：荒野":"Steam 460930","纪元1800":"Steam 916440","全境封锁2":"Steam 2221490","飙酷车神：轰鸣盛典":"Steam 2698940"}
}
K={"info_total":88,"info_checked":88,
 "reverified_items":[11,27,28,29,30,34,37,38,39,45,47,56,59,62,66,68,82,84],
 "name_check":"全部88条text/product/basis的作品名逐一核对",
 "resolved":14,"unresolved":[],
 "notes":["info#11：修复记录称已改为《完美音浪》，但文件里实际仍是《Hi-Fi Rush》。Steam国区1817230的标题是“Hi-Fi RUSH”，没有官方中文名，所以保留原名本身是对的，只是修复记录与文件不一致。建议大小写改成官方写法《Hi-Fi RUSH》（可选）。"],
 "issues":[
  {"ref":"info#19,#21,#25,#36,#43,#46,#59,#66,#72,#77,#79,#81,#87（text）；#21,#25,#36,#43,#46,#66,#72,#77,#81（product）；#79,#87（basis）","kind":"text",
   "detail":"《深海迷航2》不是官方名。Steam国区1962700和微软商店国区的官方简中名都是“Subnautica 2：异星水域”。前作“深海迷航”是官方名（Steam 264710“Subnautica - 深海迷航”），所以#55、#66里指系列的“深海迷航”不用改。",
   "fix":"统一改为《Subnautica 2：异星水域》"},
  {"ref":"info#18,#19,#27,#33,#39,#41,#67,#84（text）；#38、#55（text，不带书名号）；#18,#19,#27,#33,#38,#41,#67（product）","kind":"text",
   "detail":"inZOI有官方简中名：Steam国区2456740的标题是“inZOI (云族裔)”。",
   "fix":"统一写作《inZOI（云族裔）》或《云族裔》，与Steam国区一致"},
  {"ref":"info#58（text+product）","kind":"text",
   "detail":"MIMESIS有官方简中名：Steam国区2827200的标题是“迷魅狩猎”（KRAFTON/ReLU Games发行）。",
   "fix":"改为《迷魅狩猎》"},
  {"ref":"info#54","kind":"text",
   "detail":"《战地6》不是官方名，Steam国区2807960的标题是“战地风云™ 6”。",
   "fix":"改为《战地风云6》"},
  {"ref":"info#30","kind":"text",
   "detail":"本条文字已改写，所以完整重核了一遍：文字与quote一致。但说话人标为裴东根（CFO）这一点在逐字稿里无法确认：这段回答前没有任何发言人标题（上一个标题是Sophie Lee/IR），提问也没指定回答人。",
   "fix":"speaker留空，或另找韩文原稿确认后再填（2024Q4_transcript p0）"}
 ],
 "name_confirmed":{
  "绝地求生":"pubg.com/zh-cn官方页用《绝地求生》《PUBG绝地求生》（Steam 578080只显示英文“PUBG: BATTLEGROUNDS”）",
  "幻兽帕鲁":"Steam 1623730“Palworld / 幻兽帕鲁”","最后纪元":"Steam 899770","和平精英":"App Store国区1321803705（腾讯）",
  "深海迷航（系列/前作）":"Steam 264710","无官方中文名、保留原名正确":"Hi-Fi RUSH、PUBG: DED.NET、Dark and Darker Mobile、BGMI/BGMI Air、PUBG MOBILE、Real Cricket、Bullet Echo India"}
}
json.dump(U,open('work/checks/ubisoft_reverify_info.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(K,open('work/checks/krafton_reverify_info.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok')
