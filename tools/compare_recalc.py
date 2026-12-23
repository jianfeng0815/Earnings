"""Compare Excel-calculated values (recalc copy) with our Python formula evaluation.
usage: python -I tools/compare_recalc.py <built.xlsx> <excel_recalc.xlsx>
"""
import sys, re, pathlib, importlib.util
sys.stdout.reconfigure(encoding="utf-8")
from openpyxl import load_workbook
built = load_workbook(sys.argv[1]); calc = load_workbook(sys.argv[2], data_only=True)
spec = importlib.util.spec_from_file_location("cm", pathlib.Path(__file__).with_name("check_model.py"))
n = bad = 0
for ws in built.worksheets[1:]:
    cw = calc[ws.title]
    # simple evaluator reuse: evaluate via Excel values of referenced cells is circular; instead compare Excel result
    # against independent recomputation done here with the same grammar.
    cache = {}
    def val(coord):
        if coord in cache: return cache[coord]
        v = ws[coord].value
        if isinstance(v, str) and v.startswith("="):
            f = v[1:]
            refs = re.findall(r"[A-Z]+\d+", f)
            env = {r_: val(r_) for r_ in refs}
            if any(env[r_] is None for r_ in refs) and "ISNUMBER" not in f:
                r = None
            else:
                expr = f
                m = re.fullmatch(r"IF\(AND\(ISNUMBER\(([A-Z]+\d+)\),ISNUMBER\(([A-Z]+\d+)\),\2<>0\),(.+),\"\"\)", f)
                if m:
                    a, b = env[m.group(1)], env[m.group(2)]
                    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b == 0:
                        cache[coord] = None; return None
                    expr = m.group(3)
                expr = expr.replace("ABS(", "abs(").replace("SIGN(", "_sign(")
                for r_ in sorted(refs, key=len, reverse=True):
                    expr = re.sub(rf"\b{r_}\b", repr(env[r_]), expr)
                r = eval(expr, {"abs": abs, "_sign": lambda x: (x > 0) - (x < 0)})
            cache[coord] = r; return r
        cache[coord] = v if isinstance(v, (int, float)) else None
        return cache[coord]
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                mine = val(c.coordinate); xl = cw[c.coordinate].value
                n += 1
                if mine is None and xl in (None, ""): continue
                if not isinstance(xl, (int, float)) or mine is None or abs(mine - xl) > 1e-9 * max(1, abs(mine)):
                    bad += 1
                    if bad <= 20: print(f"MISMATCH {ws.title}!{c.coordinate} {c.value} python={mine} excel={xl}")
print(f"formulas compared: {n}, mismatches: {bad}")
