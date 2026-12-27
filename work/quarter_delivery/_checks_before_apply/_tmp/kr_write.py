import json
out={"facts_checked":575,"info_checked":0,"issues":[],
 "notes":[
  "非错误/供参考: rd 口径变化——2026Q2/Q3 DART 注明自第19期(2025)起研发费用含间接费；fact#32(2024Q1)、#495(2024Q4 YTD12=424,798)为旧口径，新口径2024年为538,651百万韩元（2026Q2 DART p35）。",
  "非错误: 多条 restated_in 与原报告值存在差异，均为原文如实抄录的后期重述/四舍五入：opex_other 2024Q2 34.9 vs 35.0、2025Q1 38.5 vs 38.6、2025Q3 47.7 vs 47.6；other 2025Q1 5.1 vs 5.2；commission 2025Q1 84.2 vs 84.1、2026Q1 297.2 vs 288.7；opex_other 2026Q1 66.5 vs 75.0（2026Q2 Release p11 重分类）；cash 2025Q4 3,180.6 vs 3,180.7；2024Q1 DART 精确值 vs Release 一位小数。",
  "非错误: oneoff/adk_opex 取自图表数据序列，已用 营业费用=常规+ADK+一次性 逐季加总（3Q25–3Q26）验证季度归属正确。",
  "非错误: 文件 2026Q2_earnings_Krafton_Announces_Second_Quarter.txt 实为 DART 반기보고서（连结），所引各页均为 연결 表；np_attr 取 3개월/누적 列正确。"
 ]}
json.dump(out,open('work/checks/krafton_verify_facts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
