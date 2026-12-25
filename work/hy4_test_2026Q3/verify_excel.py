"""Read-only verification; no eval of workbook contents, no model call."""
import pathlib, json, math, re
from openpyxl import load_workbook
P=pathlib.Path(__file__).resolve().parent; root=P.parents[1]; src=next(f for f in (root/'exports').glob('*11家*.xlsx') if not f.name.startswith('~')); original=load_workbook(src); a=load_workbook(P/'HY4候选_网易腾讯_2026Q3.xlsx'); v=load_workbook(P/'HY4候选_网易腾讯_2026Q3.xlsx',data_only=True); bench=load_workbook(P/'baseline_recalc.xlsx',data_only=True); out={}
for n in ('网易','腾讯'):
 ws=a[n]; source=original[n]; bv=bench[n]; vs=v[n]; q=next(c.column for c in ws[4] if c.value=='2026Q3'); formulas=[c for line in ws for c in line if c.data_type=='f']; changed=[c.coordinate for c in formulas if c.value!=source[c.coordinate].value]; lost=[c.coordinate for line in source for c in line if c.data_type=='f' and ws[c.coordinate].data_type!='f']; errs=[c.coordinate for line in vs for c in line if c.data_type=='e']; diff=[]; count=0
 for c in formulas:
  if c.column!=q:continue
  count+=1; rv=bv[c.coordinate].value; cv=vs[c.coordinate].value
  if isinstance(rv,(float,int)) and isinstance(cv,(float,int)) and math.isclose(cv,rv,rel_tol=1e-10,abs_tol=1e-10):continue
  if cv!=rv and not (cv in (None,'') and rv in (None,'')):diff.append([c.coordinate,ws.cell(c.row,1).value,rv,cv])
 out[n]={'all_formula_count':len(formulas),'changed_formula_strings':changed,'lost_formulas':lost,'excel_errors':errs,'q3_formula_count':count,'q3_recalculated_differences':diff}
print(json.dumps(out,ensure_ascii=False,indent=2)); (P/'formula_verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); assert not any(v['lost_formulas'] or v['changed_formula_strings'] or v['excel_errors'] for v in out.values())
