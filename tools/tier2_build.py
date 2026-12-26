"""Build the tier-2 delivery workbook on the delivered 11-company quality bar.

Deterministic only: calc rows are derived from each company's own pinned metric
contract (never guessed labels), 2023 is the folded YoY base, the delivered 11
sheets must re-build cell-for-cell identical, and no market data or basis notes
are invented for companies that lack them.

usage: python -I tools/tier2_build.py <out.xlsx> [--regression]
"""
import sys, json, pathlib, subprocess, re, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pipeline_config import Config
from openpyxl import load_workbook

CFG = Config(); ROOT = pathlib.Path(__file__).resolve().parents[1]
DELIVERED = ["tencent", "netease", "sony", "nintendo", "microsoft", "ea", "taketwo",
             "roblox", "krafton", "ubisoft", "37"]
BENCH = ROOT / "exports/游戏行业财报Model_第一档11家_2024Q1-2026Q3.xlsx"
TMP = ROOT / "work/hy4_batch/rollout_all/_tier2_build"
TMP.mkdir(parents=True, exist_ok=True)

# Company-specific, contract-reviewed calc rows. Only ids that exist in that
# company's own metrics.json and only rows whose economics are unambiguous.
CALC = {
    "century": [("rev_yoy", "营业收入同比", "yoy", "rev_q"), ("ni_yoy", "归母净利同比", "yoy", "ni_attr_q")],
    "gbits": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("opm", "营业利润率", "ratio", "op_profit", "rev")],
    "perfect": [("rev_yoy", "营业收入同比", "yoy", "rev_q")],
    "bilibili": [("rev_yoy", "总净营收同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gross_profit", "rev"),
                 ("opm", "经营利润率", "ratio", "op_profit", "rev")],
    "bandai": [("rev_yoy", "销售额同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gross_profit", "rev"),
               ("opm", "营业利润率", "ratio", "op", "rev")],
    "square": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gross_profit", "rev")],
    "segasammy": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gross_profit", "rev"),
                  ("opm", "营业利润率", "ratio", "op_income", "rev")],
    "ncsoft": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("opm", "营业利润率", "ratio", "op", "rev"),
               ("ni_yoy", "净利润同比", "yoy", "ni")],
    "netmarble": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("opm", "营业利润率", "ratio", "op", "rev"),
                  ("ni_yoy", "净利润同比", "yoy", "ni")],
    "sea": [("rev_yoy", "总营收同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gp", "rev"),
            ("opm", "经营利润率", "ratio", "op_inc", "rev")],
    "cdprojekt": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("gm", "毛利率", "ratio", "gross_profit", "rev")],
    "shiftup": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("opm", "营业利润率", "ratio", "op", "rev"),
                ("ni_yoy", "净利润同比", "yoy", "ni")],
    "kakaogames": [("rev_yoy", "营业收入同比", "yoy", "rev"), ("opm", "营业利润率", "ratio", "op_inc", "rev"),
                   ("ni_yoy", "净利润同比", "yoy", "ni")],
    "dena": [("rev_yoy", "营业收入同比", "yoy", "rev_q"), ("opm", "营业利润率", "ratio", "op_q", "rev_q")],
}
SECTION_BY_TARGET = {"yoy": "损益", "ratio": "损益"}


def calc_rows(slug):
    mp = ROOT / "work/extract" / slug / "parts/metrics.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    ids = {x["id"] for x in m}
    out = []
    for spec in CALC.get(slug, []):
        cid, label, typ = spec[:3]
        refs = spec[3:]
        if cid in ids or any(r not in ids for r in refs):
            continue
        row = {"id": cid, "label": label, "unit": "%", "section": SECTION_BY_TARGET[typ], "calc": None}
        if typ == "yoy": row["calc"] = {"type": "yoy", "of": refs[0]}
        else: row["calc"] = {"type": "ratio", "num": refs[0], "den": refs[1]}
        out.append(row)
    return out


def apply_calcs(slugs):
    """Append contract-reviewed calc rows; idempotent, only tier-2 contracts."""
    out = {}
    for s in slugs:
        mp = ROOT / "work/extract" / s / "parts/metrics.json"
        m = json.loads(mp.read_text(encoding="utf-8"))
        before = {x["id"] for x in m}
        add = calc_rows(s)
        for x in add: m.append(x)
        mp.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
        out[s] = {"before": len(before), "added": [x["id"] for x in add]}
    return out


def merge_extract(slug):
    """validate_extract.py's merge step for one company (it is not isolated)."""
    subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/validate_extract.py", slug, "all"],
                   cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")


def regression():
    """The 11 delivered sheets must re-build cell-for-cell identical."""
    out = TMP / "regression_11.xlsx"
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/build_model.py",
                        str(out)] + DELIVERED, cwd=str(ROOT), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode: raise RuntimeError(r.stdout + r.stderr)
    a, b = load_workbook(BENCH), load_workbook(out)
    diffs, formulas, comments = [], 0, 0
    if a.sheetnames != b.sheetnames: diffs.append(f"sheet names {a.sheetnames} != {b.sheetnames}")
    for name in a.sheetnames:
        x, y = a[name], b[name]
        if (x.max_row, x.max_column) != (y.max_row, y.max_column):
            diffs.append(f"{name}: dims {(x.max_row, x.max_column)} != {(y.max_row, y.max_column)}")
        for row in range(1, max(x.max_row, y.max_row) + 1):
            for col in range(1, max(x.max_column, y.max_column) + 1):
                ca, cb = x.cell(row, col), y.cell(row, col)
                if isinstance(ca.value, str) and ca.value.startswith("="): formulas += 1
                if ca.value != cb.value: diffs.append(f"{name}!{ca.coordinate}: {ca.value!r} != {cb.value!r}")
                ta = ca.comment.text if ca.comment else None
                tb = cb.comment.text if cb.comment else None
                if ta: comments += 1
                if ta != tb: diffs.append(f"{name}!{ca.coordinate}: comment differs")
    return {"sheets": len(a.sheetnames), "formulas": formulas, "comments": comments,
            "diffs": diffs[:20], "n_diffs": len(diffs), "pass": not diffs}


def build(out_path, slugs):
    merge = [r for s in slugs for r in [merge_extract(s)]]
    cands = TMP / "candidates_only.xlsx"
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/build_model.py",
                        str(cands)] + slugs, cwd=str(ROOT), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode: raise RuntimeError(r.stdout + r.stderr)
    full = TMP / "full_11_plus_tier2.xlsx"
    r2 = subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/build_model.py",
                         str(full)] + DELIVERED + slugs, cwd=str(ROOT), capture_output=True,
                        text=True, encoding="utf-8", errors="replace")
    if r2.returncode: raise RuntimeError(r2.stdout + r2.stderr)
    shutil.copy(full, out_path)
    wb = load_workbook(full)
    readme = wb["说明"]
    readme["A1"] = "游戏行业财报 Model｜第一档 11 家 + 第二档交付"
    readme["B2"] = f"{CFG.base_first}–{CFG.last}（{CFG.base_first[:4]} 年列为同比基数，默认折叠）"
    wb.save(out_path)
    return {"out": str(out_path), "sheets": wb.sheetnames, "build_stdout": r2.stdout}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "--regression":
        r = regression(); print(json.dumps(r, ensure_ascii=False, indent=2))
        (TMP / "regression.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
        sys.exit(0 if r["pass"] else 1)
    out = pathlib.Path(sys.argv[1])
    slugs = sys.argv[2:]
    a = apply_calcs(slugs)
    g = regression()
    print("regression", json.dumps(g, ensure_ascii=False))
    if not g["pass"]: raise SystemExit("delivered-11 regression failed; no workbook published")
    b = build(out, slugs)
    (TMP / "build_report.json").write_text(json.dumps({"calcs": a, "regression": g, "build": b},
                                                     ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", out, "sheets", len(b["sheets"]))
