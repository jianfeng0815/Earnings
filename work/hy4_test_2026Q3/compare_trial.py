"""Read official workbook only after the four blind response files are sealed. No model calls."""
from pathlib import Path
import json, re, math, hashlib, sys
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; SL={'netease':'网易','tencent':'腾讯'}; QT='2026Q3'; cats=['产品数据','新品管线','战略指引','业绩会问答','分析']; cand=P/'HY4候选_网易腾讯_2026Q3.xlsx'; report=P/'逐项对照_网易腾讯_2026Q3.xlsx'; bench=next(q for q in (ROOT/'exports').glob('*11家*.xlsx') if not q.name.startswith('~'))
def read(f):return json.loads(f.read_text(encoding='utf-8'))
def norm(x):return re.sub(r'\s+','',str(x)).replace('−','-').replace('’',"'").replace('–','-').casefold()
def num(f):
 try:
  # Parentheses are source formatting. Signed value = (-1 if parenthesized else 1)
  # * number * the model's explicit factor (which already encodes unit / sign conventions).
  raw=str(f['raw']).strip().replace(',','').replace('%','').replace('−','-'); return (-1 if raw.startswith('(') else 1)*float(raw.strip('()'))*float(f['factor'])
 except (ValueError,TypeError,KeyError): return None
def cm(s):
 c=Comment(s,'HY4测试'); c.width=480;c.height=165;return c
def safe(cell,x):
 cell.value=x
 if isinstance(x,str):cell.data_type='s'
def info_data(s):
 out=[]; src=read(P/(s+'_info_sources.json'))
 for n,it in enumerate(read(P/(s+'_info.json'))['items'],1):
  ev=it.get('evidence',[]); rows=[]
  for e in ev:
   ref=e.get('src',''); quote=e.get('quote',''); body=src['blocks'].get(ref,''); match=bool(quote and norm(quote) in norm(body)); rows.append([ref,quote,match]);
  # The card-clipped sources use a one-letter code plus digits and a letter (P16A), not a bare page number.
  out.append({'n':n,'type':it.get('type',''),'text':it.get('text',''),'speaker':it.get('speaker',''),'evidence':rows,'source_note':'\n'.join(f"{src['files'].get(k[:1],'未知文件')} {'行' if k.startswith('T') else '卡片' if len(k)>1 and k[-1].isalpha() else '页'}{k[1:]}：{q}" for k,q,_ in rows)})
 return out
for s in SL:
 for t in ('facts','info'):
  u=read(P/(s+'_'+t+'_usage.json')); assert u['model']=='claude-opus-5.5' and u['status']=='completed'; assert u['output_sha256']==hashlib.sha256((P/(s+'_'+t+'_raw.txt')).read_text(encoding='utf-8').encode()).hexdigest()
w=load_workbook(bench); assert all(v in w.sheetnames for v in SL.values()); rw=Workbook(); rw.active.title='结论'; rw.active.append(['公司','验收结论','说明']); out={}; review=read(P/'semantic_review.json') if (P/'semantic_review.json').exists() else {}
for sn in list(w.sheetnames):
 if sn not in set(SL.values())|{'说明'}: del w[sn]
if '说明' in w:del w['说明']
legend=w.create_sheet('说明',0); legend.append(['HY4 标准版盲测候选｜2026Q3｜不是正式发布版']); legend.append(['仅网易、腾讯的 2026Q3 直接披露数字及下方业务要点由 HY4 重新抽取。']);legend.append(['历史列、既有公式、表结构、行情沿用已交付底稿，不属于 HY4 成绩。候选原样保留，包括错误、漏项和可疑出处。']); legend.append(['两家各独立生成数字与要点，不输入旧答案；差异、费用和限制见单独的逐项对照工作簿。']);legend.column_dimensions['A'].width=115
for s,cn in SL.items():
 ws=w[cn]; col=next(c.column for c in ws[4] if c.value==QT); metrics=read(ROOT/'work/extract'/s/'parts/metrics.json'); bylab={m['label']:m for m in metrics}; fs=read(P/(s+'_facts.json'))['facts']; sources=read(P/(s+'_facts_sources.json')); groups={};
 for f in fs: groups.setdefault((f.get('period'),f.get('m')),[]).append(f)
 info=info_data(s); oldinfo=[]; facts=[]; slots={k:[] for k in cats}; inf=False; market=False; typ=''; used=set(); dtab=rw.create_sheet(cn+'数字');dtab.append(['正式表格','指标','口径','单位','Opus基准','HY4候选','数值对照','原始读数','因子','来源页','原文摘录','引文在输入页','数字在输入页']); itab=rw.create_sheet(cn+'要点'); itab.append(['对照方向','序号','分类','要点','出处 / 原文','引文逐段可定位','评审判定','对方序号 / 差异理由']);
 for r in range(6,ws.max_row+1):
  lab=ws.cell(r,1).value; rk=ws.cell(r,3).value; c=ws.cell(r,col); unit=ws.cell(r,2).value
  if lab=='本季要点（按披露季度）':inf=True;continue
  if lab=='市场数据':market=True
  if inf:
   if lab in cats:typ=lab
   if typ:
    slots[typ].append(r)
    if c.value is not None:oldinfo.append({'n':len(oldinfo)+1,'type':typ,'text':c.value,'cell':c.coordinate,'source':c.comment.text if c.comment else ''})
    c.value=None;c.comment=None
   continue
  if market or lab not in bylab or bylab[lab].get('calc') or c.data_type=='f':continue
  mid=bylab[lab]['id']; old=c.value; matches=groups.get(('current',mid),[]) if rk in ('单季','期末时点') else []; f=matches[0] if matches else {}; new=num(f) if f else None
  if f:used.add(mid)
  chk='均空' if old is None and new is None else ('漏项' if new is None else ('候选新增' if old is None else ('相符' if math.isclose(old,new,abs_tol=1e-7) else '数值不同')))
  if len(matches)>1:chk+='；候选重复'
  src=f.get('src',''); qt=f.get('quote',''); body=sources['blocks'].get(src,''); verified=bool(qt and norm(qt) in norm(body)); raw=str(f.get('raw','')); rawmatch=bool(raw and (norm(raw) in norm(body) or norm(raw).strip('()-%') in norm(body))); loc=f"{sources['files'].get(src[:1],'')} 页{src[1:]}" if src else ''
  c.value=new; c.comment=cm(f"HY4 盲测；来源：{loc}\n原文：{qt}\nraw={raw} ×{f.get('factor')}。引文页内逐字定位：{verified}") if f else None
  vals=[c.coordinate,lab,rk,unit,old,new,chk,raw,f.get('factor'),loc,qt,verified if f else None,rawmatch if f else None]; dtab.append(vals); facts.append({'m':mid,'row':vals});
 for f in fs:
  if f.get('period')=='current' and f.get('m') not in used: dtab.append(['未入模板',f.get('m'),None,None,None,num(f),'候选额外指标',str(f.get('raw')),f.get('factor'),f.get('src'),f.get('quote')])
 # Explicit comparator for all prior-year numbers given in the same report, independent from the current column.
 prior=rw.create_sheet(cn+'同期对照');prior.append(['指标ID','基准同期对照','候选同期值','数值状态','HY4页码','原文摘录']); oldfacts=read(ROOT/'work/extract'/s/'facts.json')['facts']; priorref={f['m']:f for f in oldfacts if f.get('q')=='2025Q3' and f.get('restated_in')==QT and f.get('kind') in ('Q','PIT')}; pri=[]
 for m in sorted(set(priorref)|{f.get('m') for f in fs if f.get('period')=='prior'}):
  o=priorref.get(m,{}).get('value'); f=(groups.get(('prior',m)) or [{}])[0]; n=num(f) if f else None; state=('基准未列' if o is None else '漏项' if n is None else '相符' if math.isclose(n,o,abs_tol=1e-7) else '数值不同'); prior.append([m,o,n,state,f.get('src'),f.get('quote')]); pri.append([m,o,n,state]);
 for side,lis in [('基准→候选',oldinfo),('候选→原文',info)]:
  for it in lis:
   k=str(it['n']); ass=review.get(s,{}).get('old' if side.startswith('基准') else 'new',{}).get(k,['未评','']); src=it.get('source',it.get('source_note','')); good=('；'.join('是' if y[2] else '否' for y in it['evidence']) if 'evidence' in it else None);itab.append([side,it['n'],it['type'],it['text'],src,good,*ass]);
 for kind in cats:
  for i,item in enumerate(x for x in info if x['type']==kind):
   if i>=len(slots[kind]):break  # never append past the delivered template's category block
   row=slots[kind][i]
   c=ws.cell(row,col);safe(c,item['text']+(f"（{item['speaker']}）" if item['speaker'] and item['speaker'] not in item['text'] else '')); c.comment=cm(item['source_note'] or '未附出处');c.alignment=Alignment(wrap_text=True,vertical='top');ws.row_dimensions[row].height=max(ws.row_dimensions[row].height or 20,80)
 out[s]={'facts':facts,'prior':pri,'oldinfo':oldinfo,'newinfo':info};rw.active.append([cn,review.get(s,{}).get('verdict','待评审'),review.get(s,{}).get('reason','')]);
(P/'comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');
for sh in rw.worksheets:
 sh.freeze_panes='B2';sh.auto_filter.ref=sh.dimensions
 for i,cell in enumerate(sh[1],1):
  cell.font=Font(name='微软雅黑',bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='24486A'); sh.column_dimensions[get_column_letter(i)].width=({'要点':65,'出处 / 原文':75,'原文摘录':66,'对方序号 / 差异理由':65,'指标':48,'说明':96,'来源页':48}.get(cell.value,19))
 for row in list(sh.rows)[1:]:
  for c in row:
   c.alignment=Alignment(vertical='top',wrap_text=True)
   if isinstance(c.value,str) and c.data_type=='f': c.data_type='s'
  sh.row_dimensions[row[0].row].height=95 if '要点' in sh.title else 48 if sh.title=='结论' else 38
rw.save(report); w.save(cand); print('Built',cand.name,report.name)
