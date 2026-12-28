"""Build the pilot Model workbook from work/extract/<slug>/{facts,info}.json + work/market/prices.json.
usage: python -I tools/build_model.py <out.xlsx> slug [slug ...]
Also writes work/checks/<slug>_build.txt with all consistency findings (must be reviewed; ERR lines block release).
"""
import sys, json, math, pathlib, re
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pipeline_config import Config
CFG = Config(); QS = CFG.QS; C0 = CFG.COL0
sys.stdout.reconfigure(encoding="utf-8")
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(sys.argv[1]); SLUGS = sys.argv[2:]
COL = {q: C0 + i for i, q in enumerate(QS)}
SECTION_ORDER = CFG.SECTIONS
INFO_TYPES = CFG.INFO_TYPES

F_HYPER = Font(name="微软雅黑", size=10, color="0563C1", underline="single")
F_TITLE = Font(name="微软雅黑", size=14, bold=True)
F_B = Font(name="微软雅黑", size=10, bold=True)
F_N = Font(name="微软雅黑", size=10)
F_I = Font(name="微软雅黑", size=10, italic=True, color="555555")
F_HDR = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
FILL_HDR = PatternFill("solid", fgColor="1F3864")
FILL_SEC = PatternFill("solid", fgColor="D9E1F2")
FILL_DER = PatternFill("solid", fgColor="EDEDED")
FILL_RST = PatternFill("solid", fgColor="FCE4D6")
FILL_ANA = PatternFill("solid", fgColor="FFF2CC")
FILL_BASE = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

def qparts(q): return int(q[:4]), int(q[-1])
def fiscal(q, fy_end):
    y, n = qparts(q)
    if fy_end == 12: return y, n
    start = (fy_end // 3) % 4 + 1          # first calendar quarter of the fiscal year
    fq = (n - start) % 4 + 1
    fy = y if n * 3 <= fy_end else y + 1
    return fy, fq
def fiscal_label(q, fy_end):
    fy, fq = fiscal(q, fy_end)
    return f"FY{fy}Q{fq}" if fy_end == 12 else f"FY{fy_end}/{str(fy)[2:]} Q{fq}"
def prevq(q, k=1):
    i = QS.index(q) - k
    return QS[i] if i >= 0 else None

def fmt_for(unit, vals):
    u = unit or ""
    if "%" in u or "百分" in u: return "0.0"
    dec = 0
    for v in vals:
        x = abs(float(v))
        if x == 0: continue
        s_ = f"{x:.6f}".rstrip("0")
        d = len(s_.split(".")[1]) if "." in s_ else 0
        dec = max(dec, d)
    cap = 1 if any(k in u for k in ("元", "円", "won", "韩元", "欧元", "EUR", "JPY", "KRW", "CNY", "USD")) else 2
    dec = min(dec, cap)
    return "#,##0" if dec == 0 else "#,##0." + "0" * dec

def ndec(raw):
    t = str(raw).replace(",", "").strip("()% ")
    return len(t.split(".")[1]) if "." in t else 0

def rounding_only(o, r):
    """True if difference is within one unit of the last decimal of the less precise of the two (in metric units)."""
    unit = max(10 ** (-ndec(x["raw"])) * abs(float(x["factor"])) for x in (o, r))
    return abs(o["value"] - r["value"]) <= unit * 1.0001

def is_fc(m):
    return m["id"].startswith("fc_") or m.get("label", "").startswith("公司预测")

def is_pct(m):
    u = (m.get("unit") or "")
    return "%" in u or "百分" in u or "pp" in u.lower()

def cm(text, w=420, h=160):
    c = Comment(text, "model"); c.width = w; c.height = h; return c

NOTES = json.loads((ROOT / "registry/basis_notes.json").read_text(encoding="utf-8"))
prices = json.loads((ROOT / "work/market/prices.json").read_text(encoding="utf-8")) if (ROOT / "work/market/prices.json").exists() else {}
wb = Workbook()
readme = wb.active; readme.title = "说明"
summary = []

for slug in SLUGS:
    name, fy_end, ccy = CFG.reg(slug)
    ext = ROOT / "work/extract" / slug
    F = json.loads((ext / "facts.json").read_text(encoding="utf-8"))
    I = json.loads((ext / "info.json").read_text(encoding="utf-8")) if (ext / "info.json").exists() else {"items": []}
    log = []
    mets = F["metrics"]; mby = {m["id"]: m for m in mets}
    orig = {}; rest = defaultdict(list)
    for f in F["facts"]:
        key = (f["m"], f["q"], f["kind"])
        (rest[key].append(f) if f.get("restated_in") else orig.__setitem__(key, f))

    # ---- checks: kind vs fiscal position ----
    for (m, q, k), f in orig.items():
        if is_fc(mby[m]): continue
        fy, fq = fiscal(q, fy_end)
        need = {1: "Q", 2: "YTD6", 3: "YTD9", 4: "YTD12"}[fq]
        if k.startswith("YTD") and k != need:
            log.append(f"ERR 期间错位 {m} {q}: kind={k} 但该季是财年第{fq}季，应为 {need}")
    # ---- checks: restated / comparative values vs original ----
    final = {}
    for key, f in orig.items():
        final[key] = (f["value"], f, None)
    for key, lst in rest.items():
        lst = sorted(lst, key=lambda x: x["restated_in"])
        o = orig.get(key)
        for r in lst:
            if o is None:
                log.append(f"WARN 仅有对照值 {key} 来自 {r['restated_in']}（无本期原值）")
            elif abs(r["value"] - o["value"]) > max(abs(o["value"]) * 1e-6, 1e-9) and rounding_only(o, r):
                log.append(f"OK  舍入差 {key}: 原报 {o['value']} vs {r['restated_in']} 报告 {r['value']}")
            elif abs(r["value"] - o["value"]) > max(abs(o["value"]) * 1e-6, 1e-9):
                log.append(f"CHK 对照不一致 {key}: 原报 {o['value']} ({o['file']} p{o['page']}) vs {r['restated_in']} 报告 {r['value']} ({r['file']} p{r['page']})")
            else:
                log.append(f"OK  对照一致 {key} = {o['value']} (复核于 {r['restated_in']})")
        real = [x for x in lst if o is None or not rounding_only(o, x)]
        latest = real[-1] if real else lst[-1]
        if o is not None and real and abs(latest["value"] - o["value"]) > max(abs(o["value"]) * 1e-6, 1e-9):
            final[key] = (latest["value"], latest, o)
        elif o is None:
            final[key] = (latest["value"], latest, None)
    # ---- checks: sum of quarters vs YTD ----
    for m in mby:
        if is_pct(mby[m]) or is_fc(mby[m]) or mby[m].get("section") == "股本": continue
        for q in QS:
            fy, fq = fiscal(q, fy_end)
            if fq == 1: continue
            ytd = final.get((m, q, {2: "YTD6", 3: "YTD9", 4: "YTD12"}[fq]))
            if not ytd: continue
            qs_ = [QS[QS.index(q) - j] for j in range(fq) if QS.index(q) - j >= 0]
            if len(qs_) < fq: continue
            qv = [final.get((m, x, "Q")) for x in qs_]
            if all(qv):
                s = sum(v[0] for v in qv); tol = 0.0015 * max(abs(ytd[0]), 1) + 2
                tag = "OK " if abs(s - ytd[0]) <= tol else "CHK"
                log.append(f"{tag} 单季合计vs累计 {m} {q}: Σ单季={s:.4f} 累计={ytd[0]}")

    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = "1F3864"
    ws["A1"] = f"{name}｜季度 Model 与要点（{CFG.period_label()}）"; ws["A1"].font = F_TITLE
    ws["A2"] = (f"报告币种 {ccy}；财年截至 {fy_end} 月。灰底=公式推导；橙底=已按后期报告重述（批注含原值）；"
                f"每个数字的批注含原文文件、页码与原文摘录。{CFG.base_first[:4]} 列为同比基数（已折叠，可展开）。")
    ws["A2"].font = F_I
    if NOTES.get(slug):
        ws["A3"] = "口径说明：" + "；".join(f"{i+1}. {t}" for i, t in enumerate(NOTES[slug]))
        ws["A3"].font = Font(name="微软雅黑", size=9, color="C00000")
    hdr_r, fl_r = 4, 5
    for c, t in ((1, "指标"), (2, "单位"), (3, "口径")):
        ws.cell(hdr_r, c, t); ws.cell(fl_r, c, "")
    for q in QS:
        ws.cell(hdr_r, COL[q], q); ws.cell(fl_r, COL[q], fiscal_label(q, fy_end))
    for c in range(1, C0 + len(QS)):
        for r in (hdr_r, fl_r):
            x = ws.cell(r, c); x.font = F_HDR; x.fill = FILL_HDR; x.alignment = Alignment(horizontal="center")
    r = fl_r + 1
    rowref = {}   # (metric, rowkind) -> row number

    def put_fact(rr, q, val, f, o, unit_fmt):
        c = ws.cell(rr, COL[q], val); c.number_format = unit_fmt; c.font = F_N
        src = f"{f['file']} p{f['page']}"
        txt = f"来源：{src}\n原文：{f['quote'][:160]}\nraw={f['raw']} ×{f['factor']}" + (f"\n注：{f['note']}" if f.get('note') else "")
        if o is not None:
            c.fill = FILL_RST
            txt += f"\n【重述】原报 {o['value']}（{o['file']} p{o['page']}），{f['restated_in']} 报告重述为 {val}"
        c.comment = cm(txt)

    by_sec = defaultdict(list)
    for m in mets: by_sec[m["section"]].append(m)
    for sec in SECTION_ORDER:
        if not by_sec.get(sec): continue
        ws.cell(r, 1, sec).font = F_B
        for c in range(1, C0 + len(QS)): ws.cell(r, c).fill = FILL_SEC
        r += 1
        for m in by_sec[sec]:
            mid = m["id"]
            if m.get("calc"): continue
            kinds = {k for (mm, q, k) in final if mm == mid}
            vals = [v[0] for (kk, v) in final.items() if kk[0] == mid]
            nf = fmt_for(m["unit"], vals)
            has_ytd = any(k.startswith("YTD") for k in kinds)
            if is_fc(m):
                rowref[(mid, "FC")] = r
                ws.cell(r, 1, m["label"].replace("（q=预测发布季度）", "").replace("，q=预测发布季度", "")).font = F_I
                ws.cell(r, 2, m["unit"]).font = F_I
                ws.cell(r, 3, "全年预测").font = F_I
                for q in QS:
                    hit = [v for (kk, v) in final.items() if kk[0] == mid and kk[1] == q]
                    if hit:
                        v, f, o = hit[0]
                        put_fact(r, q, v, f, o, nf)
                        ws.cell(r, COL[q]).font = F_I
                        ws.cell(r, COL[q]).comment = cm("本季发布的当前财年全年预测（非实际值）\n" + ws.cell(r, COL[q]).comment.text)
                r += 1
                continue
            # Q row (facts + derived single quarters)
            need_q = "Q" in kinds or has_ytd
            if need_q:
                derivable = False
                if is_pct(m): need_q = "Q" in kinds
                for q in QS:
                    if (mid, q, "Q") in final: continue
                    fy, fq = fiscal(q, fy_end)
                    if fq > 1 and (mid, q, {2: "YTD6", 3: "YTD9", 4: "YTD12"}[fq]) in final:
                        pq = prevq(q)
                        if pq and fiscal(pq, fy_end)[0] == fy and ((mid, pq, "Q") in final or (mid, pq, {1: "Q", 2: "YTD6", 3: "YTD9"}[fq - 1]) in final):
                            derivable = True
                if "Q" in kinds or (derivable and not is_pct(m)):
                    rowref[(mid, "Q")] = r; r += 1
            if has_ytd and kinds <= {"Q", "YTD12"} and "Q" in kinds:
                has_ytd = False   # only full-year totals: Q4 single quarter derived inline from the Q row
            if has_ytd:
                rowref[(mid, "YTD")] = r; r += 1
            if "PIT" in kinds:
                rowref[(mid, "PIT")] = r; r += 1
            for rk in ("Q", "YTD", "PIT"):
                rr = rowref.get((mid, rk))
                if not rr: continue
                lab = {"Q": "单季", "YTD": "财年累计", "PIT": "期末时点"}[rk]
                ws.cell(rr, 1, m["label"]).font = F_N
                ws.cell(rr, 2, m["unit"]).font = F_I
                ws.cell(rr, 3, lab).font = F_I
                for q in QS:
                    fy, fq = fiscal(q, fy_end)
                    if rk == "PIT":
                        k = "PIT"
                    elif rk == "Q":
                        k = "Q"
                    else:
                        k = {1: None, 2: "YTD6", 3: "YTD9", 4: "YTD12"}[fq]
                    if k and (mid, q, k) in final:
                        v, f, o = final[(mid, q, k)]
                        put_fact(rr, q, v, f, o, nf)
                    elif rk == "YTD" and fq == 1 and (mid, q, "Q") in final and rowref.get((mid, "Q")) and not is_pct(m):
                        c = ws.cell(rr, COL[q], f"={L(COL[q])}{rowref[(mid, 'Q')]}"); c.fill = FILL_DER; c.number_format = nf
                        c.comment = cm("财年第1季累计=单季", 200, 40)
                    elif rk == "Q" and fq == 4 and (mid, q, "YTD12") in final and not rowref.get((mid, "YTD")) and not is_pct(m):
                        prev3 = [QS[QS.index(q) - j] for j in (1, 2, 3)] if QS.index(q) >= 3 else []
                        if prev3 and all((mid, x, "Q") in final for x in prev3):
                            v, f, o = final[(mid, q, "YTD12")]
                            c = ws.cell(rr, COL[q], f"={v}-" + "-".join(f"{L(COL[x])}{rr}" for x in prev3))
                            c.fill = FILL_DER; c.number_format = nf
                            c.comment = cm(f"Q4 单季 = 全年 {v}（{f['file']} p{f['page']}）− 前三季单季\n原文：{f['quote'][:120]}")
                    elif rk == "Q" and fq > 1 and rowref.get((mid, "YTD")) and not is_pct(m):
                        kk = {2: "YTD6", 3: "YTD9", 4: "YTD12"}[fq]
                        pq = prevq(q)
                        if (mid, q, kk) in final and pq and fiscal(pq, fy_end)[0] == fy:
                            pk = {1: "Q", 2: "YTD6", 3: "YTD9"}[fq - 1]
                            if (mid, pq, pk) in final or (fq - 1 == 1 and (mid, pq, "Q") in final):
                                yr = rowref[(mid, "YTD")]
                                c = ws.cell(rr, COL[q], f"={L(COL[q])}{yr}-{L(COL[pq])}{yr}")
                                c.fill = FILL_DER; c.number_format = nf
                                c.comment = cm("单季=本期财年累计−上期财年累计", 240, 40)
                ws.cell(rr, 1).border = BOX
        # calc rows of this section
        for m in by_sec[sec]:
            cdef = m.get("calc")
            if not cdef: continue
            t = cdef["type"]
            ws.cell(r, 1, m["label"]).font = F_N
            ws.cell(r, 2, "%").font = F_I
            if t in ("yoy", "qoq"):
                base = rowref.get((cdef["of"], "Q")) or rowref.get((cdef["of"], "YTD"))
                ws.cell(r, 3, "同比" if t == "yoy" else "环比").font = F_I
                if base:
                    for q in QS:
                        p = prevq(q, 4 if t == "yoy" else 1)
                        if not p: continue
                        a, b = f"{L(COL[q])}{base}", f"{L(COL[p])}{base}"
                        c = ws.cell(r, COL[q], f'=IF(AND(ISNUMBER({a}),ISNUMBER({b}),{b}<>0),{a}/ABS({b})-SIGN({b}),"")')
                        c.number_format = "0.0%"; c.fill = FILL_DER
            elif t == "ratio":
                ws.cell(r, 3, "比率").font = F_I
                for rk in ("Q", "YTD", "PIT"):
                    n_, d_ = rowref.get((cdef["num"], rk)), rowref.get((cdef["den"], rk))
                    if n_ and d_:
                        for q in QS:
                            a, b = f"{L(COL[q])}{n_}", f"{L(COL[q])}{d_}"
                            c = ws.cell(r, COL[q], f'=IF(AND(ISNUMBER({a}),ISNUMBER({b}),{b}<>0),{a}/{b},"")')
                            c.number_format = "0.0%"; c.fill = FILL_DER
                        break
            r += 1

    # ---- market data ----
    pz = prices.get(slug)
    ws.cell(r, 1, "市场数据").font = F_B
    for c in range(1, C0 + len(QS)): ws.cell(r, c).fill = FILL_SEC
    r += 1
    if pz:
        pr_end, pr_avg = r, r + 1
        ws.cell(pr_end, 1, "季末收盘价"); ws.cell(pr_avg, 1, "季度平均收盘价")
        for rr in (pr_end, pr_avg):
            ws.cell(rr, 2, pz["currency"]).font = F_I; ws.cell(rr, 3, pz["ticker"]).font = F_I
        for q in QS:
            if q in pz:
                c = ws.cell(pr_end, COL[q], pz[q]["end"]); c.number_format = "#,##0.00"
                c.comment = cm(f"{pz[q].get('src', pz['source'])}，{pz[q]['end_date']} 收盘", 260, 40)
                c = ws.cell(pr_avg, COL[q], pz[q]["avg"]); c.number_format = "#,##0.00"
                c.comment = cm(f"{pz[q].get('src', pz['source'])}，季度内 {pz[q]['days']} 个交易日均值", 260, 40)
        r += 2
        sh = next((m for m in mets if m["id"] in ("shares_out", "shares")), None)
        shr = rowref.get((sh["id"], "PIT")) if sh else None
        trr = rowref.get(("treasury", "PIT"))
        if shr:
            sid = sh["id"]
            ws.cell(r, 1, "期末市值（季末收盘价×最近披露股本）"); ws.cell(r, 2, f"百万{pz['currency']}").font = F_I
            ws.cell(r, 3, "推导").font = F_I
            last = None
            for q in QS:
                if (sid, q, "PIT") in final: last = q
                if last and q in pz:
                    shares = f"{L(COL[last])}{shr}" + (f"-{L(COL[last])}{trr}" if trr and ("treasury", last, "PIT") in final else "")
                    c = ws.cell(r, COL[q], f"={L(COL[q])}{pr_end}*({shares})")
                    c.number_format = "#,##0"; c.fill = FILL_DER
                    c.comment = cm(f"股本取 {last} 披露值" + ("（已扣库存股）" if trr else ""), 220, 40)
            r += 1
        else:
            log.append("WARN 无股本数据，未计算市值")
    else:
        ws.cell(r, 1, "（价格数据未取得）").font = F_I; r += 1
        log.append("WARN 无价格数据")

    # ---- info / analysis ----
    r += 1
    ws.cell(r, 1, "本季要点（按披露季度）").font = F_B
    for c in range(1, C0 + len(QS)): ws.cell(r, c).fill = FILL_SEC
    r += 1
    items = defaultdict(list)
    for it in I["items"]:
        if it.get("q") in COL: items[(it["type"], it["q"])].append(it)
    for t in INFO_TYPES:
        n = max([len(items[(t, q)]) for q in QS] + [0])
        for k in range(n):
            ws.cell(r, 1, t if k == 0 else "").font = F_B if k == 0 else F_N
            ws.cell(r, 3, "判断" if t == "分析" else "").font = F_I
            maxlen = 0
            for q in QS:
                lst = items[(t, q)]
                if k < len(lst):
                    it = lst[k]
                    txt = it["text"] + (f"（{it['speaker']}）" if it.get("speaker") and it["speaker"] not in it["text"] else "")
                    c = ws.cell(r, COL[q], txt); c.alignment = WRAP; c.font = F_N
                    if t == "分析":
                        c.fill = FILL_ANA
                        c.comment = cm("依据：" + json.dumps(it.get("basis"), ensure_ascii=False)[:400])
                    else:
                        c.comment = cm(f"来源：{it['file']} p{it['page']}" + (f"；事件时间 {it['date']}" if it.get("date") else "") + f"\n原文：{it['quote'][:300]}")
                    maxlen = max(maxlen, len(txt))
            ws.row_dimensions[r].height = max(15, 15 * math.ceil(maxlen / 15))
            r += 1

    # ---- layout ----
    ws.column_dimensions["A"].width = 34; ws.column_dimensions["B"].width = 11; ws.column_dimensions["C"].width = 8
    for q in QS:
        ws.column_dimensions[L(COL[q])].width = 24
        if q.startswith(CFG.base_first[:4]):
            ws.column_dimensions[L(COL[q])].outlineLevel = 1
            ws.column_dimensions[L(COL[q])].hidden = True
            ws.cell(hdr_r, COL[q]).fill = PatternFill("solid", fgColor="7F7F7F")
    ws.freeze_panes = ws.cell(fl_r + 1, C0)
    ws.sheet_view.zoomScale = 90

    (ROOT / "work/checks").mkdir(parents=True, exist_ok=True)
    (ROOT / f"work/checks/{slug}_build.txt").write_text("\n".join(log), encoding="utf-8")
    nerr = sum(1 for l in log if l.startswith("ERR")); nchk = sum(1 for l in log if l.startswith("CHK"))
    nok = sum(1 for l in log if l.startswith("OK"))
    summary.append((name, len(F["facts"]), len(I["items"]), nok, nchk, nerr))
    print(f"{slug}: facts={len(F['facts'])} info={len(I['items'])} ok={nok} chk={nchk} err={nerr}")

# ---- readme ----
rows = [["游戏行业财报 Model｜试点版", ""], ["覆盖期间", f"{CFG.period_label()}（{CFG.base_first[:4]} 年列为同比基数，默认折叠）"],
        ["来源", "公司官方财报、业绩公告、业绩会 PPT；业绩会逐字稿含第三方转写；股价来自 Yahoo Finance"],
        ["列", "按自然季排列；第二行表头为公司财年标签"],
        ["颜色", "灰底=公式推导；橙底=按后期报告重述；黄底=分析判断"],
        ["批注", "每个数字和要点的批注都写明原文文件、页码和原文摘录"], ["", ""],
        ["公司", "数字条数", "要点条数", "交叉核对一致", "待复核", "错误"]] + [list(s) for s in summary]
for i, row in enumerate(rows, 1):
    for j, v in enumerate(row, 1):
        c = readme.cell(i, j, v)
        c.font = F_B if i in (1, 8) else F_N
        if i > 8 and j == 1 and v:
            # 目录里的公司名一键切到对应工作表；每张公司表 A1 也放回目录。
            c.hyperlink = f"#'{v}'!A1"
            c.font = F_HYPER
            ws = wb[v]
            back = ws["A1"]
            back.hyperlink = "#'说明'!A9"
            back.font = F_HYPER
readme["A1"].font = F_TITLE
readme.freeze_panes = "A9"
readme.column_dimensions["A"].width = 14; readme.column_dimensions["B"].width = 70
OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print("saved", OUT)
