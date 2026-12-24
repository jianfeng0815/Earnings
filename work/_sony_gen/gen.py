import sys, json, re
sys.path.insert(0, r"D:\Claude-Workspace\Earnings\work\_sony_gen")
from lib import *
OUT = ROOT/"work"/"extract"/"sony"/"parts"
OUT.mkdir(parents=True, exist_ok=True)

NUMRE = re.compile(r"^-?[\d,]+(\.\d+)?%?$|^N/A$|^-$|^\(-?[\d,]+(\.\d+)?$")
SMALLINT = re.compile(r"^\d{1,2}$")
LA = r"(?=-?[\d,.]+%? )"
FN = r"(?: \d{1,2}(?:,\d{1,2})?)?"

def toks_after(t, pos):
    res = []; i = pos
    for m in re.finditer(r"\S+", t[pos:]):
        tk = m.group(0); end = pos + m.end()
        if tk == "|": continue
        if SMALLINT.match(tk): continue
        if NUMRE.match(tk): res.append((tk, end))
        else: break
    return res

def grab(f, page, anchors, idx):
    t = pages(f)[page]; pos = 0; start = None
    for a in anchors:
        m = re.compile(a).search(t, pos)
        if not m: raise Exception(f"anchor {a!r} not found {f} p{page}")
        start = m.start(); pos = m.end()
    tl = toks_after(t, pos)
    if idx >= len(tl): raise Exception(f"idx {idx} out of {len(tl)} {f} p{page} {anchors}")
    tk, end = tl[idx]
    return tk, t[start:end]

def qshift(q, n):
    y, k = int(q[:4]), int(q[5]); k += n
    while k < 1: k += 4; y -= 1
    while k > 4: k -= 4; y += 1
    return f"{y}Q{k}"

facts = {}   # per q list
errs = []
def add(m, q, kind, f, page, anchors, idx, factor, restated_in=None):
    try:
        raw, quote = grab(f, page, anchors, idx)
    except Exception as e:
        errs.append(f"{m} {q} {f}: {e}"); return None
    if raw in ("N/A", "-"):
        errs.append(f"{m} {q} {f}: raw {raw}"); return None
    v = round(float(raw.replace(",", "").replace("%", "")) * factor, 6)
    d = {"m": m, "q": q, "kind": kind, "raw": raw, "factor": factor, "value": v, "file": f, "page": page, "quote": quote}
    if restated_in: d["restated_in"] = restated_in
    facts.setdefault(restated_in and q or q, []).append(d)
    return d

# ---------- Supplemental config ----------
CFG = {  # q: (seg, ext, gns, ebitda, own idx, mau own idx, unit factor)
 "2024Q1": dict(seg=4, ext=5, gns=10, own=8, mau=7),
 "2024Q2": dict(seg=4, ext=5, gns=10, own=5, mau=4),
 "2024Q3": dict(seg=4, ext=5, gns=10, own=6, mau=5),
 "2024Q4": dict(seg=4, ext=5, gns=10, own=7, mau=6),
 "2025Q1": dict(seg=4, ext=5, gns=15, own=8, mau=7),
 "2025Q2": dict(seg=4, ext=5, gns=12, own=5, mau=4),
 "2025Q3": dict(seg=4, ext=5, gns=12, own=6, mau=5),
 "2025Q4": dict(seg=4, ext=5, gns=12, own=7, mau=6),
 "2026Q1": dict(seg=4, ext=5, gns=12, own=8, mau=7),
 "2026Q3": dict(seg=4, ext=4, gns=11, own=6, mau=5),
}
GNS_ROWS = {  # metric: label regex
 "gns_hw": r"Hardware"+FN+" "+LA,
 "gns_game_sw": r"Game Software"+FN+" "+LA,
 "gns_phys": r"Physical Software"+FN+" "+LA,
 "gns_digital": r"Digital Software"+FN+" "+LA,
 "gns_addon": r"Add-on Content"+FN+" "+LA,
 "gns_othersw": r"Other Software"+FN+" "+LA,
 "gns_net": r"Network Services"+FN+" "+LA,
 "gns_other": r"Others"+FN+" "+LA,
}
UNIT_ROWS = {
 "ps5_units": r"PlayStation®5 hardware"+FN+" "+LA,
 "sw_units": r"Full game software"+FN+r" \(PlayStation®4/ PlayStation®5\) "+LA,
 "fp_units": r"First[- ]party titles "+LA,
 "dl_ratio": r"Full game software digital download ratio"+FN+r" \(PlayStation®4/ PlayStation®5\) "+LA,
}
def seg_anchors(q):
    """returns dict m -> (anchors_cur, anchors_prior)"""
    if q <= "2025Q1":
        G = [r"Cons\. Total excl\. Financial"+(r" 3" if q=="2025Q1" else "")+" Sales"]
        oi_cur = r"OI \(before tariff impact\) 4" if q=="2025Q1" else r"\bOI\b"
        d = {"grp_rev": (G, G), "grp_oi": ([r"Cons\. Total excl\. Financial"+(r" 3" if q=="2025Q1" else "")+" Sales", oi_cur],)*2}
    else:
        R = [r"Total Sales"]
        if q in ("2025Q2","2025Q3","2025Q4"):
            oc, op = r"OI \(after tariff impact\) 2", r"OI \(before tariff impact\) 2"
        else:
            oc = op = r"\bOI\b"
        d = {"grp_rev": (R, R), "grp_oi": ([r"Total Sales", oc], [r"Total Sales", op])}
    d["gns_rev"] = ([r"G&NS", r"Sales"],)*2
    d["gns_oi"] = ([r"G&NS", r"Sales", r"\bOI\b"],)*2
    return d

def do_supp(q):
    c = CFG[q]; f = fname(q, "Supplemental"); factor = 1 if q == "2026Q3" else 0.001
    own = c["own"]; prior = own - 5
    def emit(m, anchors_c, anchors_p, page, fac, own_idx=own, prior_idx=prior, kind="Q"):
        add(m, q, kind, f, page, anchors_c, own_idx, fac)  # own
        pq = qshift(q, -4)
        if q <= "2024Q4":
            add(m, pq, kind, f, page, anchors_p, prior_idx, fac)   # 2023 base
        else:
            add(m, pq, kind, f, page, anchors_p, prior_idx, fac, restated_in=q)
        if q == "2026Q3":
            add(m, "2025Q2", kind, f, page, anchors_p, 0, fac, restated_in=q)
            add(m, "2026Q2", kind, f, page, anchors_c, 5, fac, restated_in=q)
    for m, (ac, ap) in seg_anchors(q).items():
        emit(m, ac, ap, c["seg"], factor)
    # ext
    GN = r"G&NS "+LA
    ext = {"gns_ext_total": [GN], "gns_ext_dsac": [GN, r"Digital Software and Add-on Content"],
           "gns_ext_hw": [GN, r"Digital Software and Add-on Content", r"Hardware and Others"]}
    # Network services in ext table not a metric
    for m, a in ext.items():
        emit(m, a, a, c["ext"], factor)
    for m, lab in GNS_ROWS.items():
        emit(m, [lab], [lab], c["gns"], factor)
    emit("gns_rev_chk", [r"Segment Total Sales"], [r"Segment Total Sales"], c["gns"], factor) if False else None
    for m, lab in UNIT_ROWS.items():
        emit(m, [lab], [lab], c["gns"], 1)
    mau = [r"Monthly Active Users"+FN+" "+LA]
    mo = c["mau"]
    add("mau", q, "PIT", f, c["gns"], mau, mo, 1)
    pq = qshift(q, -4)
    if q <= "2024Q4": add("mau", pq, "PIT", f, c["gns"], mau, mo-4, 1)
    else: add("mau", pq, "PIT", f, c["gns"], mau, mo-4, 1, restated_in=q)
    if q == "2026Q3":
        add("mau", "2025Q2", "PIT", f, c["gns"], mau, 0, 1, restated_in=q)
        add("mau", "2026Q2", "PIT", f, c["gns"], mau, 4, 1, restated_in=q)

for q in CFG: do_supp(q)

# ---------- grp_ni ----------
NI = r"Net income attributable to Sony Group Corporation.s stockholders"
# 2024Q1 from consolidated report p19 (quarter, w/o Financial)
f = fname("2024Q1", "Consolidated")
pat = r"Net income of Sony without Financial Services ¥ - ¥ - ¥"
add("grp_ni", "2024Q1", "Q", f, 19, [r"Three months ended March 31 2023 Restated 2024", r"Net income of Sony without Financial Services ¥ - ¥ - ¥ "+r"(?=\d)"][:0] or [r"Net income of Sony without Financial Services ¥ - ¥ - ¥"], 1, 0.001) if False else None
t = pages(f)[19]
m = re.search(r"Net income of Sony without Financial Services ¥ - ¥ - ¥ ([\d,]+) ¥ ([\d,]+) ¥", t)
# the second table on p19 is the three-month table; find occurrence containing 169,165
for m in re.finditer(r"Net income of Sony without Financial Services ¥ - ¥ - ¥ ([\d,]+) ¥ ([\d,]+) ¥ - ¥ -", t):
    if m.group(2) == "169,165":
        for q, raw in (("2023Q1", m.group(1)), ("2024Q1", m.group(2))):
            facts.setdefault(q, []).append({"m": "grp_ni", "q": q, "kind": "Q", "raw": raw, "factor": 0.001,
                "value": round(float(raw.replace(",", "")) * 0.001, 6), "file": f, "page": 19, "quote": m.group(0)})
# 2024Q2..Q4 from presentation p3
for q in ("2024Q2", "2024Q3", "2024Q4"):
    f = fname(q, "presentation"); t = pages(f)[3]
    m = re.search(r"(-?[\d.,]+) (-?[\d.,]+) " + NI.replace(".s", "ʼs"), t)
    for qq, raw in ((q, m.group(1)), (qshift(q, -4), m.group(2))):
        facts.setdefault(qq, []).append({"m": "grp_ni", "q": qq, "kind": "Q", "raw": raw, "factor": 1,
            "value": float(raw), "file": f, "page": 3, "quote": m.group(0)})
# EBITDA tables (billions) 2025Q1.. : own + comparator
EB = {"2025Q1": (11, 8), "2025Q2": (10, 5), "2025Q3": (10, 6), "2025Q4": (10, 7), "2026Q1": (10, 8), "2026Q3": (9, 6)}
for q, (pg_, own) in EB.items():
    f = fname(q, "Supplemental")
    add("grp_ni", q, "Q", f, pg_, [NI], own, 1)
    pq = qshift(q, -4)
    add("grp_ni", pq, "Q", f, pg_, [NI], own - 5, 1, restated_in=q)
    if q == "2026Q3":
        add("grp_ni", "2025Q2", "Q", f, pg_, [NI], 0, 1, restated_in=q)
        add("grp_ni", "2026Q2", "Q", f, pg_, [NI], 5, 1, restated_in=q)
# 2025Q1 own file is the 'without Financial Services' table first -> own idx8 (FY24 Q4 224.4), prior idx3 (169.2 = 2024Q1)

# ---------- 2026Q2 6-K ----------
f = fname("2026Q2", "earnings")
def k6(m, page, anchors):
    add(m, "2026Q2", "Q", f, page, anchors, 1, 0.001)
    add(m, "2025Q2", "Q", f, page, anchors, 0, 0.001, restated_in="2026Q2")
k6("grp_rev", 4, [r"Consolidated total"])
k6("grp_oi", 4, [r"Consolidated operating income"])
k6("gns_rev", 4, [r"Game & Network Services - Customers", r"Total"])
k6("gns_oi", 4, [r"Operating income \(loss\):", r"Game & Network Services"])
k6("gns_ext_dsac", 4, [r"Game & Network Services Digital Software and Add-on Content"])
k6("gns_ext_hw", 4, [r"Game & Network Services Digital Software and Add-on Content", r"Hardware and Others"])
k6("gns_ext_total", 4, [r"Game & Network Services Digital Software and Add-on Content", r"Hardware and Others", r"Total"])
# grp_ni 6-K p1
t = pages(f)[1]
m = re.search(r"June 30, 2026 \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| ([\d,]+) \| [\d.]+ June 30, 2025 \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+ \| ([\d,]+) \|", t)
for q, raw, ri in (("2026Q2", m.group(1), None), ("2025Q2", m.group(2), "2026Q2")):
    d = {"m": "grp_ni", "q": q, "kind": "Q", "raw": raw, "factor": 0.001, "value": round(float(raw.replace(",", ""))*0.001, 6), "file": f, "page": 1, "quote": m.group(0)}
    if ri: d["restated_in"] = ri
    facts.setdefault(q, []).append(d)

# ---------- shares ----------
SH = [("2024Q2", "Consolidated", 3, r"As of June 30, 2024", 0.000005),
      ("2024Q3", "Consolidated", 3, r"As of September 30, 2024", 1e-6),
      ("2024Q4", "Consolidated", 3, r"As of December 31, 2024", 1e-6),
      ("2025Q1", "Consolidated", 3, r"As of March 31, 2025", 1e-6),
      ("2025Q2", "Consolidated", 3, r"As of June 30, 2025", 1e-6),
      ("2025Q3", "Consolidated", 3, r"As of September 30, 2025", 1e-6),
      ("2025Q4", "Consolidated", 3, r"As of December 31, 2025", 1e-6),
      ("2026Q1", "Consolidated", 3, r"As of March 31, 2026", 1e-6),
      ("2026Q2", "earnings", 1, r"As of June 30, 2026", 1e-6),
      ("2026Q3", "Financial_Statements", 3, r"As of September 30, 2026", 1e-6)]
for q, kd, pg_, a, fac in SH:
    add("shares_out", q, "PIT", fname(q, kd), pg_, [a], 0, fac)
add("shares_out", "2024Q1", "PIT", fname("2024Q3", "Consolidated"), 3, [r"As of March 31, 2024"], 0, 1e-6, restated_in="2024Q3")

# ---------- ps5 cumulative ----------
f = fname("2026Q3", "Supplemental"); t = pages(f)[12]
m = re.search(r"As of March 31, Number of cumulative sell-in units \(million\) 2021 7\.8 2022 19\.3 2023 38\.4 2024 59\.2 2025 77\.7 2026 93\.7", t)
for q, raw in (("2023Q1", "38.4"), ("2024Q1", "59.2"), ("2025Q1", "77.7"), ("2026Q1", "93.7")):
    facts.setdefault(q, []).append({"m": "ps5_cum_sellin", "q": q, "kind": "PIT", "raw": raw, "factor": 1, "value": float(raw),
        "file": f, "page": 12, "quote": m.group(0), "restated_in": "2026Q3"})

# ps5 restated by 2026Q1 for 2025Q3/Q4 (already prior idx for 2025Q1 file only gives 2025Q1) -> add explicit
f = fname("2026Q1", "Supplemental")
for qq, idx in (("2025Q3", 6), ("2025Q4", 7)):
    add("ps5_units", qq, "Q", f, 12, [UNIT_ROWS["ps5_units"]], idx - 5 + 5 if False else idx - 5 + 5 if False else idx - 0, 1, restated_in="2026Q1") if False else None
# 2026Q1 file blocks: FY24 idx0-4, FY25 idx5-9 -> FY25 Q2=idx6, Q3=idx7
for qq, idx in (("2025Q3", 6), ("2025Q4", 7)):
    add("ps5_units", qq, "Q", f, 12, [UNIT_ROWS["ps5_units"]], idx, 1, restated_in="2026Q1")

f = fname("2026Q3", "Supplemental")
add("mau", "2026Q1", "PIT", f, 11, [r"Monthly Active Users"+FN+" "+LA], 3, 1, restated_in="2026Q3")
# ---------- write ----------
allq = sorted(facts)
for q in allq:
    # dedupe by key
    seen = set(); out = []
    for d in facts[q]:
        k = (d["m"], d["q"], d["kind"], d.get("restated_in"))
        if k in seen: errs.append(f"dup {k}"); continue
        seen.add(k); out.append(d)
    (OUT/f"facts_{q}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("written", allq)
print("\n".join(errs) if errs else "no errors")
