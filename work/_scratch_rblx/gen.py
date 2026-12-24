import re, json, sys, pathlib, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path("D:/Claude-Workspace/Earnings")
T = ROOT / "work/text/roblox"
OUT = ROOT / "work/extract/roblox/parts"
_c = {}
def load(f):
    if f not in _c:
        t = (T / f).read_text(encoding="utf-8")
        marks = [(m.start(), m.end(), int(m.group(1))) for m in re.finditer(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)]
        _c[f] = (t, marks)
    return _c[f]
def page_at(f, pos):
    t, marks = load(f); p = 1
    if not marks: return 0
    for s, e, n in marks:
        if s <= pos: p = n
        else: break
    return p
def page_body(f, page):
    t, marks = load(f)
    for i, (s, e, n) in enumerate(marks):
        if n == page:
            end = marks[i + 1][0] if i + 1 < len(marks) else len(t)
            return e, t[e:end]
    raise KeyError((f, page))
def parse_raw(raw):
    s = str(raw).strip().replace(",", "")
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()").strip()
    v = float(s)
    return -v if neg else v

facts = []; keys = set(); log = []
def add(m, q, kind, raw, factor, f, page, quote, restated=None):
    key = (m, q, kind, restated)
    if key in keys:
        log.append(f"DUP {key}"); return
    keys.add(key)
    d = dict(m=m, q=q, kind=kind, raw=raw, factor=factor, value=round(parse_raw(raw) * factor, 10), file=f, page=page, quote=quote)
    if restated: d["restated_in"] = restated
    d["_part"] = q if q.startswith("2023") else f[:6]
    facts.append(d)

NUM = r"[\s\u200b\ue081\ue082$]*(\(?[\d,]+(?:\.\d+)?\)?)[\ue081\ue082]?"
def sp(x): return x.replace(" ", r"[\s\u200b]+")
def row(f, anchor, label, n=2):
    t, _ = load(f); anchor = sp(anchor); label = sp(label)
    for a in re.finditer(anchor, t):
        s0 = a.end(); seg = t[s0:s0 + 7000]
        m = re.search(r"(?m)^[ \t]*(?:" + label + r")[ \t]*(?:\(\w{1,2}\))*[ \t]*\|([^\n]*)", seg)
        if m:
            cells = [c.replace(" ", "").replace("\r", "") for c in m.group(1).split("|")]
            return page_at(f, s0 + m.start()), m.group(0).strip(), cells
        m = re.search(r"(?:" + label + r")(?:\(\w{1,2}\))*" + NUM * n, seg)
        if m:
            return page_at(f, s0 + m.start()), m.group(0), [g.replace(" ", "") for g in m.groups()]
    raise KeyError((f, anchor, label))

def add_row(metric, f, anchor, label, maps, fac, n=2, flip=False):
    try:
        pg, quote, cells = row(f, anchor, label, n)
    except KeyError as e:
        log.append(f"MISSING {metric} {f[:6]} {label}"); return False
    for idx, q, kind, rest in maps:
        raw = cells[idx]
        fe = -fac if (flip and raw.startswith("(")) else fac
        add(metric, q, kind, raw, fe, f, pg, quote, rest)
    return True

def qf(q, kind="earn"):
    n = q[5]
    if kind == "earn": return f"{q}_earnings_Roblox_10{'K' if n == '4' else 'Q'}.txt"
    return f"{q}_presentation_Roblox_{'Shareholder_Letter' if q == '2026Q2' else 'Presentation'}.txt"
QS = [f"{y}Q{n}" for y in (2024, 2025, 2026) for n in (1, 2, 3, 4)][:11]
def prevq(q): return f"{int(q[:4]) - 1}{q[4:]}"
def fac(q): return 1 if q in ("2026Q1", "2026Q2") else 0.001
def rest_of(q): return q if prevq(q) >= "2024Q1" else None

IS = [("rev", r"Revenue"), ("cor", r"Cost of revenue"), ("devex", r"Developer exchange fees"),
      ("infra_ts", r"Infrastructure and trust & safety"), ("rd", r"Research and development"),
      ("ga", r"General and administrative"), ("sm", r"Sales and marketing"),
      ("opex_total", r"Total costs? and expenses"), ("opinc", r"Loss from operations"),
      ("ni_cons", r"Consolidated net loss"), ("ni", r"Net loss attributable to common stockholders"),
      ("eps", r"Net loss per share attributable to common stockholders, basic and diluted")]
A_IS = r"STATEMENTS OF OPERATIONS"
A_BK = r"Reconciliation of revenue to bookings:"
A_EB = r"Reconciliation of consolidated net loss to Adjusted EBITDA"
A_FCF = r"operating activities to free cash flow:"

for q in QS:
    n = q[5]; f = qf(q); fc = fac(q); pq = prevq(q); rs = rest_of(q)
    if q == "2026Q3": continue
    # ---- income statement ----
    if n != "4":
        for m_, lab in IS:
            add_row(m_, f, A_IS, lab, [(0, q, "Q", None), (1, pq, "Q", rs)], 1 if m_ == "eps" else fc)
    else:
        for m_, lab in IS:
            add_row(m_, f, A_IS, lab, [(0, q, "YTD12", None), (1, pq, "YTD12", rs)], 1 if m_ == "eps" else fc)
        if q == "2025Q4":
            fp = qf(q, "pres")
            for m_, lab in IS:
                if m_ == "rev": continue
                add_row(m_, fp, A_IS, lab, [(0, q, "Q", None), (1, pq, "Q", rs)], 1 if m_ == "eps" else fc, n=4)
    # ---- bookings / deferred revenue change / adjusted EBITDA / SBC ----
    if n != "4":
        ok = add_row("bookings", f, A_BK, "Bookings", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
        src = f
        if not ok: src = qf(q, "pres")
        if not ok: add_row("bookings", src, A_BK, "Bookings", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
        add_row("def_rev_chg", src, A_BK, "Change in deferred revenue", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
        add_row("adj_ebitda", f, A_EB, "Adjusted EBITDA", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
        add_row("sbc", f, A_EB, "Stock-based compensation expense", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
    else:
        fp = qf(q, "pres")
        add_row("rev", fp, A_BK, "Revenue", [(0, q, "Q", None), (1, pq, "Q", rs)], fc, n=4)
        add_row("bookings", fp, A_BK, "Bookings", [(0, q, "Q", None), (1, pq, "Q", rs), (2, q, "YTD12", None), (3, pq, "YTD12", rs)], fc, n=4)
        add_row("def_rev_chg", fp, A_BK, "Change in deferred revenue", [(0, q, "Q", None), (1, pq, "Q", rs), (2, q, "YTD12", None), (3, pq, "YTD12", rs)], fc, n=4)
        add_row("adj_ebitda", fp, A_EB, "Adjusted EBITDA", [(0, q, "Q", None), (1, pq, "Q", rs)], fc, n=2)
        add_row("sbc", fp, A_EB, "Stock-based compensation expense", [(0, q, "Q", None), (1, pq, "Q", rs)], fc, n=2)
        add_row("adj_ebitda", f, A_EB, "Adjusted EBITDA", [(0, q, "YTD12", None), (1, pq, "YTD12", rs)], fc)
        add_row("sbc", f, A_EB, "Stock-based compensation expense", [(0, q, "YTD12", None), (1, pq, "YTD12", rs)], fc)
    # ---- revenue by region ----
    kind = "YTD12" if n == "4" else "Q"
    for m_, lab in [("rev_us", r"United States and Canada"), ("rev_eu", r"Europe"),
                    ("rev_apac", r"Asia-Pacific, including Australia and New Zealand"), ("rev_row", r"Rest of world")]:
        add_row(m_, f, r"summarizes revenue by region", lab, [(0, q, kind, None), (2, pq, kind, rs)], fc)
    # ---- FCF (presentation, single quarter) ----
    fp = qf(q, "pres")
    add_row("cfo", fp, A_FCF, r"Net cash and cash equivalents provided by operating activities", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
    add_row("capex", fp, A_FCF, r"Acquisition of property and equipment", [(0, q, "Q", None), (1, pq, "Q", rs)], fc, flip=True)
    add_row("fcf", fp, A_FCF, r"Free cash flow", [(0, q, "Q", None), (1, pq, "Q", rs)], fc)
    # ---- balance sheet ----
    bmap = [(0, q, "PIT", None)]
    if (n == "1") or q == "2025Q4":
        bmap.append((1, f"{int(q[:4]) - 1}Q4", "PIT", rs if q != "2024Q1" else None))
    for m_, lab in [("def_rev", "Deferred revenue—current portion"),
                    ("def_rev_nc", "Deferred revenue—net of current portion"),
                    ("devex_liab", r"Developer exchange liability")]:
        add_row(m_, f, r"BALANCE SHEETS", lab, bmap, fc)
    # ---- shares outstanding (A+B) ----
    t, _ = load(f)
    mm = re.search(r"5,000,000 authorized as of [A-Za-z]+ \d+, \d{4} and [A-Za-z]+ \d+, \d{4},\s+([\d,]+) and ([\d,]+) shares issued and outstanding", t)
    pg = page_at(f, mm.start())
    add("shares_out", q, "PIT", mm.group(1), 0.001, f, pg, mm.group(0))
    if n == "1" or q == "2025Q4":
        add("shares_out", f"{int(q[:4]) - 1}Q4", "PIT", mm.group(2), 0.001, f, pg, mm.group(0), rs if q != "2024Q1" else None)

# ---- regex KPI facts ----
def rx(metric, q, kind, f, pattern, factor=1, restated=None, grp=1):
    t, _ = load(f)
    m = re.search(sp(pattern), t)
    if not m: log.append(f"RXMISS {metric} {q} {pattern}"); return
    add(metric, q, kind, m.group(grp), factor, f, page_at(f, m.start()), m.group(0), restated)
E = "earn"
for q in ["2024Q1", "2024Q2", "2024Q3", "2025Q1", "2025Q2", "2025Q3"]:
    rx("dau", q, "Q", qf(q), r"of our ([\d.]+) million average DAUs")
for q in ["2026Q1", "2026Q2"]:
    rx("dau", q, "Q", qf(q), r"of our ([\d.]+) million average Daily Active Users")
rx("dau", "2024Q4", "Q", "2024Q4_transcript_Roblox_Transcript.txt", r"DAUs in Q4,\s+([\d.]+) million")
rx("dau", "2025Q4", "Q", qf("2025Q4", "pres"), r"DAUs grew 69% year-over-year to ([\d.]+) million")
P = lambda q: qf(q, "pres")
WS = r"[\s\u200b]+"
rx("hours", "2024Q1", "Q", P("2024Q1"), r"Hours Engaged[^.]{1,20}were ([\d.]+) billion")
rx("hours", "2024Q2", "Q", P("2024Q2"), r"Hours were ([\d.]+) billion")
rx("hours", "2024Q3", "Q", P("2024Q3"), r"Hours totaled ([\d.]+) billion")
rx("hours", "2024Q4", "Q", "2024Q4_transcript_Roblox_Transcript.txt", r"Hours, ([\d.]+) billion hours of engagement in Q4")
rx("hours", "2025Q1", "Q", P("2025Q1"), r"hours engaged were ([\d.]+) billion")
rx("hours", "2025Q2", "Q", P("2025Q2"), r"Hours engaged[^.]{1,20}were ([\d.]+) billion")
rx("hours", "2025Q3", "Q", P("2025Q3"), r"Hours engaged: ([\d.]+)B")
rx("hours", "2025Q4", "Q", P("2025Q4"), r"Hours grew 88% year-over-year to ([\d.]+) billion")
rx("hours", "2026Q1", "Q", P("2026Q1"), r"Hours grew 43%" + WS + r"year-over-year to" + WS + r"([\d.]+) billion")
rx("hours", "2026Q2", "Q", P("2026Q2"), r"Hours grew 5%" + WS + r"year-over-year to" + WS + r"([\d.]+) billion")
rx("mup", "2024Q2", "Q", P("2024Q2"), r"Monthly Unique Payers reached an all-time high of ([\d.]+) million")
rx("mup", "2024Q3", "Q", P("2024Q3"), r"MUPs.{1,3} which reached an all-time high of ([\d.]+) million")
rx("mup", "2024Q4", "Q", P("2024Q4"), r"MUPs.{1,3} which reached ([\d.]+) million")
rx("mup", "2025Q1", "Q", P("2025Q1"), r"Monthly Unique Payers \(.{1,4}MUPs.{1,4}\) reached ([\d.]+) million")
rx("mup", "2025Q2", "Q", P("2025Q2"), r"all-time record of ([\d.]+) million")
rx("mup", "2025Q3", "Q", P("2025Q3"), r"Average MUPs: ([\d.]+)M")
rx("mup", "2025Q4", "Q", P("2025Q4"), r"MUPs increased to ([\d.]+) million")
rx("mup", "2026Q1", "Q", P("2026Q1"), r"increased to" + WS + r"([\d.]+) million, up 52%")
rx("mup", "2026Q2", "Q", P("2026Q2"), r"increased to" + WS + r"([\d.]+) million, up 15%")
rx("abpmup", "2024Q3", "Q", P("2024Q3"), r"ABPMUP which increased to \$([\d.]+) from")
rx("abpmup", "2024Q4", "Q", P("2024Q4"), r"which increased to \$([\d.]+) from \$23\.65")
rx("abpmup", "2025Q1", "Q", P("2025Q1"), r"increased 1\.2% to \$([\d.]+) from")
rx("abpmup", "2025Q2", "Q", P("2025Q2"), r"Payer were \$([\d.]+), up 6%")
# cash and investments
rx("cash_inv", "2024Q1", "PIT", P("2024Q1"), r"totalled \$([\d,]+) million as of March 31, 2024", 0.001)
rx("cash_inv", "2024Q2", "PIT", P("2024Q2"), r"totalled \$([\d,.]+) million as of June 30, 2024", 0.001)
rx("cash_inv", "2024Q3", "PIT", P("2024Q3"), r"totalled \$([\d,.]+) million as of September 30, 2024", 0.001)
rx("cash_inv", "2025Q2", "PIT", P("2025Q2"), r"investments reached \$([\d.]+) billion as of June 30, 2025")
rx("cash_inv", "2025Q3", "PIT", P("2025Q3"), r"investments was \$([\d.]+) billion as of September 30, 2025")
rx("cash_inv", "2025Q4", "PIT", P("2025Q4"), r"investments was \$([\d.]+) billion as of December 31, 2025")
rx("cash_inv", "2026Q1", "PIT", P("2026Q1"), r"investments" + WS + r"was \$([\d.]+) billion as of March 31, 2026")
rx("cash_inv", "2026Q2", "PIT", P("2026Q2"), r"investments was \$([\d.]+) billion as of" + WS + r"June 30, 2026")

# ---- Data Sheet / Supplemental ----
DSF = "2026Q3_presentation_Roblox_Q3_2026_Investor_Data_Sheet.txt"
SUPP = "2026Q3_earnings_Roblox_Supplemental_Materials.txt"
Q13 = ["2024Q1", "2024Q2", "2024Q3", "2024Q4", None, "2025Q1", "2025Q2", "2025Q3", "2025Q4", None, "2026Q1", "2026Q2", "2026Q3"]
Q11 = ["2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
Q9 = ["2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
def tokre(tk):
    tk = tk.replace(" ", "")
    return re.escape(tk).replace(r"\$", r"\$\s*")
def seq(f, page, label, tokens):
    off, body = page_body(f, page)
    pat = (r"(?:" + label + r"\S*\s+)?" if label else "") + r"(?<![\d,.])" + r"\s+".join(tokre(x) for x in tokens) + r"(?![\d,.%])"
    m = re.search(pat, body)
    if not m:
        log.append(f"SEQMISS p{page} {label} {tokens[:3]}"); return None
    return m.group(0)
def dsraw(tk):
    tk = tk.replace(" ", "").replace("~", "")
    if tk.startswith("($"): return tk[2:-1], -1
    if tk.startswith("$("): return tk[2:-1], -1
    return tk.replace("$", ""), 1
def ds_add(metric, f, page, label, tokens, kind="Q", primary=True, only_primary=False, qmap=None, scale=1):
    quote = seq(f, page, label, tokens)
    if quote is None: return
    ql = qmap or (Q13 if len(tokens) == 13 else Q11 if len(tokens) == 11 else Q9)
    assert len(ql) == len(tokens), (metric, len(tokens))
    for tk, q in zip(tokens, ql):
        if q is None: continue
        raw, sg = dsraw(tk)
        if q == "2026Q3":
            if primary: add(metric, q, kind, raw, sg * scale, f, page, quote, None)
        elif not only_primary:
            add(metric, q, kind, raw, sg * scale, f, page, quote, "2026Q3")

D = DSF
# p1 income statement
ds_add("rev", D, 1, "Revenue", "$801 $894 $919 $988 $3,602 $1,035 $1,081 $1,360 $1,415 $4,891 $1,442 $1,469 $1,572".split())
ds_add("opex_total", D, 1, "Total costs and expenses", "1,104 1,131 1,199 1,232 4,665 1,290 1,403 1,656 1,774 6,123 1,736 1,698 1,855".split())
ds_add("opinc", D, 1, "Loss from operations", "(303) (237) (280) (244) (1,063) (255) (322) (296) (359) (1,232) (294) (229) (283)".split())
ds_add("ni_cons", D, 1, "Consolidated net loss", "(272) (207) (241) (221) (941) (216) (280) (258) (318) (1,072) (248) (185) (230)".split())
ds_add("ni", D, 1, "Net loss attributable to common stockholders", "($271) ($206) ($240) ($219) ($936) ($215) ($278) ($256) ($316) ($1,065) ($246) ($183) ($227)".split())
ds_add("adj_ebitda", D, 1, "Adjusted EBITDA", "($7) $67 $54 $66 $180 $58 $18 $46 $3 $125 $99 $152 $138".split())
ds_add("cor", D, 1, "Cost of revenue", "179 199 205 219 225 236 296 315 294 292 318".split())
ds_add("devex", D, 1, "Developer exchange fees", "202 208 232 281 282 316 428 477 423 363 403".split())
ds_add("infra_ts", D, 1, "Infrastructure and trust & safety", "227 221 245 222 242 261 321 329 324 363 385".split())
ds_add("rd", D, 1, "Research and development", "362 362 365 355 374 385 399 411 422 420 435".split())
ds_add("ga", D, 1, "General and administrative", "98 106 99 105 119 152 145 164 209 199 203".split())
ds_add("sm", D, 1, "Sales and marketing", "36 35 53 50 48 53 67 78 64 61 111".split())
ds_add("sbc", D, 1, "Stock-based compensation expense", "241 252 265 258 259 285 287 298 275 282 298".split())
# p2 bookings, regions
ds_add("bookings", D, 2, "Bookings", "$924 $955 $1,129 $1,362 $4,369 $1,207 $1,438 $1,922 $2,222 $6,788 $1,731 $1,557 $1,697".split(), primary=False)
ds_add("rev_us", D, 2, "US & Canada", "$510 $566 $583 $623 $647 $670 $817 $836 $838 $846 $895".split())
ds_add("rev_eu", D, 2, "Europe", "146 163 168 183 194 204 265 281 295 304 325".split())
ds_add("rev_apac", D, 2, "APAC", "85 95 96 103 109 116 153 164 169 175 191".split())
ds_add("rev_row", D, 2, "ROW", "61 69 73 79 85 91 126 134 140 144 161".split())
ds_add("bk_us", D, 2, "US & Canada", "$550 $588 $701 $862 $719 $839 $1,048 $1,215 $897 $843 $907".split())
ds_add("bk_eu", D, 2, "Europe", "$181 $184 $215 $253 233 294 408 493 407 345 360".split())
ds_add("bk_apac", D, 2, "APAC", "$107 $101 $116 $140 141 176 244 275 227 200 226".split())
ds_add("bk_row", D, 2, "ROW", "$86 $83 $97 $107 113 129 221 239 200 168 204".split())
# p3 DAU / hours
ds_add("dau_us", D, 3, "US & Canada", "16 17 20 18 20 21 26 24 23 22 24".split())
ds_add("dau_eu", D, 3, "Europe", "21 21 22 21 24 26 34 34 28 26 32".split())
ds_add("dau_apac", D, 3, "APAC", "19 20 22 22 26 36 46 43 41 41 42".split())
ds_add("dau_row", D, 3, "ROW", "21 22 25 24 28 30 45 43 39 34 40".split())
ds_add("hrs_us", D, 3, "US & Canada", "3.9 4.2 5.3 4.4 4.9 5.7 7.7 6.3 5.9 5.8 6.6".split())
ds_add("hrs_eu", D, 3, "Europe", "4.5 4.3 5.0 4.6 5.2 6.1 9.1 8.1 6.4 5.9 8.0".split())
ds_add("hrs_apac", D, 3, "APAC", "3.9 4.5 5.1 4.9 5.7 8.8 11.7 11.2 10.0 9.7 9.9".split())
ds_add("hrs_row", D, 3, "ROW", "4.3 4.3 5.3 4.8 5.9 6.8 11.1 9.5 8.7 7.5 9.3".split())
ds_add("dau", D, 3, "Total DAUs", "78 80 89 85 83 98 112 152 144 127 132 123 138".split())
ds_add("hours", D, 3, "Total Hours Engaged", "16.7 17.4 20.7 18.7 73.5 21.7 27.4 39.6 35.2 123.9 31.1 28.8 33.8".split())
# p4
ds_add("abpdau_us", D, 4, "US & Canada", "$33.95 $34.36 $35.51 $47.79 $36.46 $40.69 $40.18 $50.92 $38.93 $38.63 $38.52".split())
ds_add("abpdau_eu", D, 4, "Europe", "$8.44 $8.91 $9.90 $11.95 $9.88 $11.49 $12.04 $14.37 $14.33 $13.35 $11.20".split())
ds_add("abpdau_apac", D, 4, "APAC", "$5.67 $5.00 $5.21 $6.29 $5.37 $4.95 $5.27 $6.33 $5.47 $4.90 $5.37".split())
ds_add("abpdau_row", D, 4, "ROW", "$4.05 $3.84 $3.84 $4.51 $4.02 $4.29 $4.90 $5.59 $5.12 $4.88 $5.07".split())
ds_add("mup", D, 4, "Average Monthly Unique Payers", "15.6 16.5 19.1 18.9 20.2 23.4 35.8 36.7 30.7 27.0 30.3".split())
ds_add("abpmup", D, 4, None, "$19.68 $19.34 $19.70 $23.97 $19.92 $20.48 $17.88 $20.18 $18.78 $19.25 $18.69".split())
ds_add("abpdau", D, 4, "Total ABPDAU", "$11.89 $12.01 $12.70 $15.97 $12.34 $12.86 $12.68 $15.38 $13.12 $12.66 $12.29".split())
# p5
ds_add("cfo", D, 5, None, "$239 $151 $247 $184 $822 $444 $199 $546 $607 $1,796 $629 $318 $395".split(), primary=False)
ds_add("fcf", D, 5, None, "$191 $112 $218 $121 $641 $427 $177 $443 $307 $1,353 $596 $294 $364".split(), primary=False)
ds_add("shares_out", D, 5, "Shares of Class A and Class B Common stock outstanding", "640 647 656 666 666 678 693 702 708 708 716 714 716".split(), kind="PIT", primary=False)
ds_add("headcount", D, 5, "Ending headcount", "~2500 ~2400 ~2400 ~2500 ~2600 ~2800 ~3000 ~3100 ~3100 ~3300 ~3400".split(), kind="PIT", primary=False)
ds_add("eps", D, 5, None, "$(0.43) $(0.32) $(0.37) $(0.33) $(1.44) $(0.32) $(0.41) $(0.37) $(0.45) $(1.54) $(0.35) $(0.26) $(0.32)".split())
# Supplemental 2026Q3 primaries
def supp_one(metric, page, pattern, q="2026Q3", kind="Q", factor=1, restated=None, grp=1):
    off, body = page_body(SUPP, page)
    m = re.search(pattern, body)
    if not m: log.append(f"SUPPMISS {metric} p{page}"); return
    add(metric, q, kind, m.group(grp), factor, SUPP, page, m.group(0), restated)
supp_one("bookings", 34, r"Bookings\s+\$\s*(1,697)\s+\$1,922")
supp_one("def_rev_chg", 34, r"Change in deferred revenue\s+(136)\s+573")
supp_one("cfo", 36, r"operating\s+activities\s+\$\s*(395)\s+\$\s*546")
supp_one("capex", 36, r"Acquisition of property and equipment\s+\ue081(28)\ue082")
supp_one("fcf", 36, r"Free cash flow\s+\$(364)\s+\$443")
supp_one("shares_out", 26, r"Shares of Class A and B Common stock\s+outstanding\s+(716)\s+702", kind="PIT")
supp_one("headcount", 21, r"Headcount(?:\s+\S*(?:2400|2500|2600|2800|3000|3100|3100|3300))+\s+\S*?(3400)", kind="PIT")
ds_add("cash_inv", SUPP, 23, "Total cash, cash equivalents, and investments", "$3.9 $4.0 $4.5 $4.7 $5.2 $5.5 $6.2 $6.1 $6.2".split(), kind="PIT")

# ---- write ----
mets = []
def M(i, label, unit, sec, calc=None): mets.append(dict(id=i, label=label, unit=unit, section=sec, calc=calc))
M("rev", "营业收入 Revenue", "百万美元", "损益"); M("rev_yoy", "收入同比", "%", "损益", {"type": "yoy", "of": "rev"})
M("cor", "收入成本 Cost of revenue（支付渠道费等）", "百万美元", "损益")
M("devex", "开发者兑换费 Developer exchange fees", "百万美元", "损益")
M("devex_pct", "开发者兑换费占收入比", "%", "损益", {"type": "ratio", "num": "devex", "den": "rev"})
M("infra_ts", "基础设施与信任安全 Infrastructure and trust & safety", "百万美元", "损益")
M("rd", "研发费用 Research and development", "百万美元", "损益")
M("ga", "管理费用 General and administrative", "百万美元", "损益")
M("sm", "销售费用 Sales and marketing", "百万美元", "损益")
M("opex_total", "总成本费用 Total costs and expenses", "百万美元", "损益")
M("opinc", "营业亏损 Loss from operations", "百万美元", "损益")
M("opm", "营业利润率", "%", "损益", {"type": "ratio", "num": "opinc", "den": "rev"})
M("ni_cons", "合并净亏损 Consolidated net loss", "百万美元", "损益")
M("ni", "归母净亏损 Net loss attributable to common stockholders", "百万美元", "损益")
M("eps", "每股净亏损 Net loss per share（基本及摊薄）", "美元", "损益")
M("adj_ebitda", "调整后EBITDA Adjusted EBITDA（非GAAP）", "百万美元", "损益")
M("sbc", "股权激励费用 Stock-based compensation", "百万美元", "损益")
M("bookings", "Bookings（非GAAP）", "百万美元", "运营KPI"); M("bookings_yoy", "Bookings同比", "%", "运营KPI", {"type": "yoy", "of": "bookings"})
M("def_rev_chg", "递延收入变动 Change in deferred revenue", "百万美元", "运营KPI")
M("dau", "日活 DAUs（期间平均）", "百万", "运营KPI"); M("dau_yoy", "DAU同比", "%", "运营KPI", {"type": "yoy", "of": "dau"})
M("hours", "使用时长 Hours engaged", "十亿小时", "运营KPI")
M("abpdau", "人均Bookings ABPDAU（总体）", "美元", "运营KPI")
M("mup", "月均付费用户 MUPs", "百万", "运营KPI")
M("abpmup", "人均付费用户Bookings ABPMUP", "美元", "运营KPI")
M("headcount", "期末员工数（约数）", "人", "运营KPI")
for p, nm in [("us", "美加"), ("eu", "欧洲"), ("apac", "亚太"), ("row", "其他")]:
    M(f"dau_{p}", f"DAU 分区：{nm}", "百万", "分部")
for p, nm in [("us", "美加"), ("eu", "欧洲"), ("apac", "亚太"), ("row", "其他")]:
    M(f"hrs_{p}", f"Hours 分区：{nm}", "十亿小时", "分部")
for p, nm in [("us", "美加"), ("eu", "欧洲"), ("apac", "亚太"), ("row", "其他")]:
    M(f"abpdau_{p}", f"ABPDAU 分区：{nm}", "美元", "分部")
for p, nm in [("us", "美加"), ("eu", "欧洲"), ("apac", "亚太"), ("row", "其他")]:
    M(f"bk_{p}", f"Bookings 分区：{nm}（按付款人账单国）", "百万美元", "分部")
for p, nm in [("us", "美加"), ("eu", "欧洲"), ("apac", "亚太"), ("row", "其他")]:
    M(f"rev_{p}", f"收入分区：{nm}（账单国）", "百万美元", "分部")
M("cfo", "经营现金流 Operating cash flow", "百万美元", "资产负债与现金")
M("capex", "资本开支 Acquisition of property and equipment", "百万美元", "资产负债与现金")
M("fcf", "自由现金流 Free cash flow（非GAAP）", "百万美元", "资产负债与现金")
M("def_rev", "递延收入（流动）Deferred revenue—current", "百万美元", "资产负债与现金")
M("def_rev_nc", "递延收入（非流动）Deferred revenue—non-current", "百万美元", "资产负债与现金")
M("devex_liab", "应计开发者兑换负债 Developer exchange liability", "百万美元", "资产负债与现金")
M("cash_inv", "现金及投资合计 Total cash, cash equivalents and investments", "十亿美元", "资产负债与现金")
M("shares_out", "期末股本 A+B类", "百万股", "股本")
(OUT / "metrics.json").write_text(json.dumps(mets, ensure_ascii=False, indent=1), encoding="utf-8")
for p in OUT.glob("facts_*.json"): p.unlink()
byp = collections.defaultdict(list)
for d in facts:
    byp[d.pop("_part")].append(d)
for p, lst in byp.items():
    (OUT / f"facts_{p}.json").write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(facts), "facts"); print("\n".join(log))
