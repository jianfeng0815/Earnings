"""Evaluate every formula in the built workbook (our limited grammar) and run sanity rules.
usage: python -I tools/check_model.py <xlsx>
Writes work/checks/model_check.txt. Lines starting with ERR must be resolved before release.
Grammar produced by build_model.py:
  =X1            =X1-Y1          =X1*Y1[/n]
  =IF(AND(ISNUMBER(a),ISNUMBER(b),b<>0),a/ABS(b)-SIGN(b),"")   (growth)
  =IF(AND(ISNUMBER(a),ISNUMBER(b),b<>0),a/b,"")                (ratio)
"""
import sys, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
from openpyxl import load_workbook
ROOT = pathlib.Path(__file__).resolve().parents[1]
wb = load_workbook(sys.argv[1])
out = []
REF = r"\$?([A-Z]{1,3})\$?(\d+)"

for ws in wb.worksheets[1:]:
    cache = {}
    def val(coord):
        if coord in cache: return cache[coord]
        v = ws[coord].value
        if isinstance(v, str) and v.startswith("="):
            f = v[1:]
            m = re.fullmatch(r"IF\(AND\(ISNUMBER\(([A-Z]+\d+)\),ISNUMBER\(([A-Z]+\d+)\),\2<>0\),\1/ABS\(\2\)-SIGN\(\2\),\"\"\)", f)
            m2 = re.fullmatch(r"IF\(AND\(ISNUMBER\(([A-Z]+\d+)\),ISNUMBER\(([A-Z]+\d+)\),\2<>0\),\1/\2,\"\"\)", f)
            if m:
                a, b = val(m.group(1)), val(m.group(2))
                r = (a / abs(b) - (1 if b > 0 else -1)) if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b != 0 else None
            elif m2:
                a, b = val(m2.group(1)), val(m2.group(2))
                r = a / b if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b != 0 else None
            elif re.fullmatch(r"[A-Z]+\d+", f):
                r = val(f)
            elif re.fullmatch(r"[A-Z]+\d+-[A-Z]+\d+", f):
                a, b = (val(x) for x in f.split("-"))
                r = a - b if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None
                if r is None: out.append(f"ERR {ws.title}!{coord} 公式引用空格：{v}")
            elif re.fullmatch(r"[A-Z]+\d+\*\([A-Z]+\d+(-[A-Z]+\d+)?\)", f):
                p = re.findall(r"[A-Z]+\d+", f)
                vs = [val(x) for x in p]
                r = vs[0] * (vs[1] - (vs[2] if len(vs) > 2 else 0)) if all(isinstance(x, (int, float)) for x in vs) else None
            elif re.fullmatch(r"-?[\d.]+(-[A-Z]+\d+){3}", f):
                parts = re.findall(r"[A-Z]+\d+", f); base = float(re.match(r"-?[\d.]+", f).group())
                vs = [val(x) for x in parts]
                r = base - sum(vs) if all(isinstance(x, (int, float)) for x in vs) else None
                if r is None: out.append(f"ERR {ws.title}!{coord} 公式引用空格：{v}")
            else:
                out.append(f"ERR {ws.title}!{coord} 无法识别的公式 {v}"); r = None
            cache[coord] = r
            return r
        cache[coord] = v if isinstance(v, (int, float)) else None
        return cache[coord]

    hdr = {c.column_letter: c.value for c in ws[4] if c.value}
    for row in ws.iter_rows(min_row=6):
        label = row[0].value or ""; kind = row[2].value or ""; unit = row[1].value or ""
        for c in row[3:]:
            if not (isinstance(c.value, str) and c.value.startswith("=")): continue
            r = val(c.coordinate)
            q = hdr.get(c.column_letter)
            if r is None: continue
            if kind == "单季" and r < 0 and any(k in label for k in ("收入", "营收", "Revenue", "Sales", "sales", "销售额", "Bookings", "bookings")):
                out.append(f"ERR {ws.title}!{c.coordinate} {label} {q} 推导单季为负 {r:.3f}")
            if kind == "同比" and abs(r) > 3:
                out.append(f"CHK {ws.title}!{c.coordinate} {label} {q} 同比 {r:.1%} 绝对值>300%")
            if kind == "比率" and not (-1.5 <= r <= 1.5):
                out.append(f"CHK {ws.title}!{c.coordinate} {label} {q} 比率 {r:.1%} 超出常理")
        # percent-unit facts must be in 0..100 scale; a ratio such as 流动比率
        # 348.7% is legitimately above 100 (it is a ratio, not a share).
        # 官方财报直接披露的同比增长率（如 Remedy "Change in revenue, % 226.0%"）
        # 以及营业利润率（如 "Operating profit, % of revenue -135.1%"）都
        # 可以超过 ±100%；这里的 ±100 只用来抓小数/百分数换算错位。
        if (unit == "%" and kind not in ("同比", "比率") and
                not re.search(r"比率|ratio|率|覆盖率|同比|增长|变动|margin|% of", label, re.I)):
            for c in row[3:]:
                if isinstance(c.value, (int, float)) and not (-100 <= c.value <= 100):
                    out.append(f"ERR {ws.title}!{c.coordinate} {label} 百分比数值 {c.value} 超出 ±100")
    out.append(f"--- {ws.title}: 公式 {len(cache)} 个已求值")

p = ROOT / "work/checks/model_check.txt"; p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(out), encoding="utf-8")
print("\n".join(l for l in out if not l.startswith("OK")))
