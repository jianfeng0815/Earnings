import pathlib,json
from openpyxl import load_workbook
p=pathlib.Path('work/hy4_test_2026Q3');D=json.loads((p/'comparison.json').read_text(encoding='utf-8'));V=json.loads((p/'formula_verification.json').read_text(encoding='utf-8'))
B=load_workbook(p/'逐项对照_网易腾讯_2026Q3.xlsx');s=B['结论'];s['A2']='说明';s['B1']='2026Q3 HY4 盲测｜网易、腾讯';s['B2']='按已交付 11 家 Opus 版的标准逐项对照；数字、同期对照、要点和公式四部分分开判定。';out={}
for n,k,row in [('网易','netease',2),('腾讯','tencent',3)]:
 d=D[k];v=V[n];F=d['facts'];P=d['prior'];expected=sum(x['row'][6]!='均空' for x in F);same=sum(x['row'][6]=='相符' for x in F);bad=[x['row'][1] for x in F if x['row'][6] not in ('相符','均空')];pbad=[x[0] for x in P if x[3] not in ('相符','基准未列')];R=json.loads((p/'semantic_review.json').read_text(encoding='utf-8'))[k];miss=[q for q,a in R['old'].items() if a[0]=='未覆盖'];unsupported=[(q,a[0],a[1]) for q,a in R['new'].items() if a[0] not in ('原文支持','等义')]
 print(n,'facts',same,'/',expected,'bad',bad,'prior bad',pbad,'missing key info',miss,'candidate semantic problem',len(unsupported),'formula mismatch',v['q3_formula_erroneous_results'])
 out[n]={'facts_matching':same,'facts_expected':expected,'facts_problem':bad,'prior_problem':pbad,'missing_baseline_points':miss,'candidate_semantic_flags':[x[0] for x in unsupported],'formula_mismatch':v['q3_formula_erroneous_results']}
 s.cell(row,1,n);s.cell(row,2,'不通过');s.cell(row,3,f'本期数字 {same}/{expected} 与基准一致；另有 {len(bad)} 格数值/缺项、同期对照 {len(pbad)} 项、基准重要信息漏 {len(miss)} 条、候选语义问题 {len(unsupported)} 处。公式文本和历史列未改，Q3 公式实算差异 {v["q3_formula_erroneous_results"]} 处。不能据此开始 35 家批量交付。')
B.save(p/'逐项对照_网易腾讯_2026Q3.xlsx');(p/'verdict.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('saved verdict')
