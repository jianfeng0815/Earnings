from pathlib import Path
import json,re,urllib.parse,requests,time
import pymupdf as fitz
P=Path(__file__).resolve().parent
R=Path('D:/Antigravity-workspace/Earnings/cache/raw_docs'); target=P/'short_response.json'; assert not target.exists(); get=lambda s,t:json.loads((P/f'{s}_{t}_sources.json').read_text(encoding='utf-8'))['blocks'];
ne=get('netease','facts')['E11']; tc=get('tencent','facts')['H5']; net=get('netease','info')['E2']; ne='\n'.join(l for l in ne.splitlines() if any(x in l for x in ('in thousands','Months Ended','September 30','2025  2026','USD (Note','Net revenues ','Gross profit ','Operating profit '))); tc='\n'.join(l for l in tc.splitlines() if any(x in l for x in ('months ended','30 September','2026  2025','in millions','Revenues ','Gross profit ','Operating profit '))); net=' '.join(net.split()); net=net[net.index('Marvel Rivals'):net.index('We also began')]; f=next((R/'tencent').rglob('2026Q3_presentation*.pdf'))
with fitz.open(f) as d:
 pg=d[15]; w,h=pg.rect.width,pg.rect.height; crops=[pg.get_text(clip=fitz.Rect(x*w,.12*h,z*w,.50*h),sort=True) for x,z in [(0,.5),(.5,1)]]
data='\n'.join(['网易财报第11页：',ne,'腾讯港交所公告第5页：',tc,'网易财报第2页：',net,'腾讯演示第16页左上独立卡：',crops[0],'腾讯演示第16页右上独立卡：',crops[1]]); prompt='请直接给出两家公司2026Q3各自的收入、毛利、经营利润（单位百万元）和各两条最有信息的游戏产品要点，保留限定词。只输出 JSON {"网易":{"数字":[收入,毛利,经营利润],"要点":["...","..."]},"腾讯":{"数字":[收入,毛利,经营利润],"要点":["...","..."]}}。\n'+data
(P/'short_evidence.txt').write_text(prompt,encoding='utf-8'); env=json.loads((Path.home()/'.claude/settings.json').read_text(encoding='utf-8-sig'))['env'];base=env['ANTHROPIC_BASE_URL'];assert urllib.parse.urlsplit(base).hostname=='127.0.0.1';st=time.time();mdl='ttsw-codex-hy4std';r=requests.post(base.rstrip('/')+'/v1/responses',headers={'Authorization':'Bearer '+env['ANTHROPIC_AUTH_TOKEN']},json={'model':mdl,'input':prompt,'max_output_tokens':3000,'stream':True},stream=True,timeout=(8,100));r.raise_for_status();r.encoding='utf-8';txt='';end={}
for line in r.iter_lines(decode_unicode=True):
 if not line.startswith('data: {'):continue
 e=json.loads(line[6:]); typ=e.get('type');
 if typ=='response.output_text.delta':txt+=e.get('delta','')
 if typ in ('response.completed','response.incomplete','response.failed'):end=e['response']
assert end.get('model')==mdl; out={k:end.get(k) for k in ('id','model','status','incomplete_details','usage')};out.update(text=txt,seconds=round(time.time()-st,2),started_epoch=st); target.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(out,ensure_ascii=False))
