"""Build parts/ for slug 37 (三七互娱) by locating labels in page text and copying numbers verbatim.
usage: python -I work/extract/37/_build/build.py <ROOT>
"""
import sys, re, json, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(sys.argv[1])
TEXT = ROOT / "work" / "text" / "37"
OUT = ROOT / "work" / "extract" / "37" / "parts"
OUT.mkdir(parents=True, exist_ok=True)
YUAN = 0.000001
TOK = re.compile(r"—|-?\d{1,3}(?:,\d{3})*(?:\.\d{2})?%?")

FILES = {p.name[:6]: p.name for p in TEXT.glob("*.txt")}

class Doc:
    def __init__(self, q):
        self.name = FILES[q]
        t = (TEXT / self.name).read_text(encoding="utf-8")
        parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
        self.pages = [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
        # full original text + normalized with mapping
        self.orig = ""
        self.pstart = []  # (orig offset, page)
        for pg, body in self.pages:
            self.pstart.append((len(self.orig), pg))
            self.orig += body
        self.nmap = [i for i, c in enumerate(self.orig) if not c.isspace()]
        self.norm = "".join(self.orig[i] for i in self.nmap)

    def page_of(self, oi):
        pg = None
        for off, p in self.pstart:
            if off <= oi: pg = p
        return pg

    def find(self, anchors, label, col):
        pos = 0
        for a in anchors:
            m = re.compile(a).search(self.norm, pos)
            if not m: raise SystemExit(f"{self.name}: anchor {a} not found after {pos}")
            pos = m.end()
        m = re.compile(label).search(self.norm, pos)
        if not m: raise SystemExit(f"{self.name}: label {label} not found")
        toks = list(TOK.finditer(self.norm, m.end()))
        t = toks[col]
        # guard: tokens must be close to label (no long gap)
        if t.start() - m.end() > 400: raise SystemExit(f"{self.name}: token far from label {label}")
        o0, o1 = self.nmap[m.start()], self.nmap[t.end() - 1] + 1
        p0, p1 = self.page_of(o0), self.page_of(o1 - 1)
        if p1 - p0 > 1: raise SystemExit(f"{self.name}: quote spans pages {p0}-{p1} for {label}")
        return t.group(0), p0, self.orig[o0:o1], (p0 != p1)

facts = {}
spans = []
def add(src, m, q, kind, anchors, label, col, unit="yuan", restated=None):
    d = DOCS[src]
    raw, pg, quote, span = d.find(anchors, label, col)
    if raw == "—": raise SystemExit(f"{src} {m} {q}: got dash")
    if unit == "yuan":
        factor = YUAN
    elif unit == "pct":
        factor = 1
        if not raw.endswith("%"): raise SystemExit(f"{src} {m} {q}: expected pct got {raw}")
    if unit == "yuan" and raw.endswith("%"): raise SystemExit(f"{src} {m} {q}: expected amount got {raw}")
    v = float(raw.replace(",", "").replace("%", ""))
    f = {"m": m, "q": q, "kind": kind, "raw": raw, "factor": factor, "value": round(v * factor, 10),
         "file": d.name, "page": pg, "quote": quote}
    if restated: f["restated_in"] = restated
    facts.setdefault(src, []).append(f)
    if span: spans.append((src, m, q, kind))

DOCS = {q: Doc(q) for q in FILES}

def prevy(q): return f"{int(q[:4]) - 1}{q[4:]}"

MAIN = {"rev": r"营业收入（元）", "np": r"归属于上市公司股东的净利润（元）",
        "np_ded": r"归属于上市公司股东的扣除非经常性损益的净利润（元）", "ocf": r"经营活动产生的现金流量净额（元）"}
IS = {"cogs": r"其中：营业成本", "sell": r"销售费用", "admin": r"管理费用", "rd": r"研发费用",
      "fin": r"财务费用", "op": r"营业利润（亏损以.{1,3}号填列）"}
IS_EXTRA = {"rev": r"其中：营业收入", "np": r"归属于母公司(?:所有者|股东)的净利润(?:（净亏损以.{1,3}号填列）)?"}
IS_A = r"\d、合并(年初到报告期末)?利润表"
BS_A = r"\d、合并资产负债表"
CF_A = r"\d、合并(年初到报告期末)?现金流量表"
BS = {"cash": r"货币资金", "cl": r"合同负债", "shares": r"所有者权益：股本"}
SEG_A = r"营业收入构成"
GM_A = r"占公司营业收入或营业利润10%以上"
MAIN_A = r"主要会计数据和财务指标"

for src in sorted(FILES):
    y, qq = src[:4], src[5]
    isfirst = src >= "2024Q1"
    py = prevy(src)
    is_cmp = py >= "2024Q1"  # prior-year column is a comparison (restated_in) vs a 2023 base
    rs = src if is_cmp else None
    kind = {"1": "Q", "2": "YTD6", "3": "YTD9", "4": "YTD12"}[qq]
    # --- main table
    if qq in "124":
        for mid, lab in MAIN.items():
            add(src, mid, src, kind, [MAIN_A], lab, 0)
            add(src, mid, py, kind, [MAIN_A], lab, 1, restated=rs)
    else:  # Q3: 本报告期, %, YTD, %
        for mid, lab in MAIN.items():
            if mid != "ocf":
                add(src, mid, src, "Q", [MAIN_A], lab, 0)
            add(src, mid, src, "YTD9", [MAIN_A], lab, 2)
        # prior-year YTD9 from statements
        for mid in ("rev", "np"):
            add(src, mid, py, "YTD9", [IS_A], IS_EXTRA[mid], 1, restated=rs)
        add(src, "ocf", py, "YTD9", [CF_A], r"经营活动产生的现金流量净额", 1, restated=rs)
    # --- income statement items
    for mid, lab in IS.items():
        add(src, mid, src, kind, [IS_A], lab, 0)
        add(src, mid, py, kind, [IS_A], lab, 1, restated=rs)
    # --- balance sheet PIT
    for mid, lab in BS.items():
        add(src, mid, src, "PIT", [BS_A], lab, 0)
    if src == "2024Q1":
        for mid, lab in BS.items():
            add(src, mid, "2023Q4", "PIT", [BS_A], lab, 1)
    if src == "2025Q4":
        for mid, lab in BS.items():
            add(src, mid, "2024Q4", "PIT", [BS_A], lab, 1, restated="2025Q4")
    # --- segments (H1 / FY)
    if qq in "24":
        rows = [("rev_mobile", [SEG_A, "分产品"], "移动游戏"), ("rev_web", [SEG_A, "分产品"], "网页游戏"),
                ("rev_other", [SEG_A, "分产品"], "其他"), ("rev_dom", [SEG_A, "分地区"], "境内"),
                ("rev_os", [SEG_A, "分地区"], "境外"), ("rev_game", [SEG_A, "分行业"], "网络游戏行业")]
        if qq == "4":
            rows += [("rev_self", [SEG_A, "分销售模式"], "自营"), ("rev_joint", [SEG_A, "分销售模式"], "联运及其他")]
        for mid, anc, lab in rows:
            add(src, mid, src, kind, anc, lab, 0)
            add(src, mid, py, kind, anc, lab, 2, restated=rs)
        for mid, lab in [("gm_game", "网络游戏行业"), ("gm_mobile", "移动游戏"), ("gm_web", "网页游戏"),
                         ("gm_dom", "境内"), ("gm_os", "境外")]:
            add(src, mid, src, kind, [GM_A], lab, 2, unit="pct")
    # --- annual: quarterly breakdown tables
    if qq == "4":
        QA = [r"分季度主要财务指标"]
        labs = {"rev": r"营业收入", "np": r"归属于上市公司股东的净利润",
                "np_ded": r"归属于上市公司股东的扣除非经常性损益的净利润", "ocf": r"经营活动产生的现金流量净额"}
        for mid, lab in labs.items():
            for i in range(4):
                q = f"{y}Q{i + 1}"
                add(src, mid, q, "Q", QA, lab, i, restated=(None if i == 3 else src))
        QB = [SEG_A, r"第一季度第二季度第三季度第四季度第一季度第二季度第三季度第四季度"]
        for mid, lab in [("rev", r"营业收入"), ("np", r"归属于上市公司股东的净利润")]:
            for i in range(4):
                q = f"{int(y) - 1}Q{i + 1}"
                base = (y == "2024" and i > 0)
                add(src, mid, q, "Q", QB, lab, 4 + i, restated=(None if base else src))
                # also current-year columns as a check (not stored): compare later

# ---- metrics
M = lambda i, l, u, s, c=None: {"id": i, "label": l, "unit": u, "section": s, "calc": c}
metrics = [
    M("rev", "营业收入", "百万元", "损益"),
    M("rev_yoy", "营业收入同比（单季）", "%", "损益", {"type": "yoy", "of": "rev"}),
    M("cogs", "营业成本", "百万元", "损益"),
    M("sell", "销售费用", "百万元", "损益"),
    M("admin", "管理费用", "百万元", "损益"),
    M("rd", "研发费用", "百万元", "损益"),
    M("fin", "财务费用", "百万元", "损益"),
    M("op", "营业利润", "百万元", "损益"),
    M("np", "归属于上市公司股东的净利润", "百万元", "损益"),
    M("np_yoy", "归母净利润同比", "%", "损益", {"type": "yoy", "of": "np"}),
    M("np_ded", "归母扣除非经常性损益的净利润", "百万元", "损益"),
    M("rev_game", "网络游戏行业收入（分行业）", "百万元", "分部"),
    M("gm_game", "网络游戏行业毛利率", "%", "分部"),
    M("rev_mobile", "移动游戏收入", "百万元", "分部"),
    M("gm_mobile", "移动游戏毛利率", "%", "分部"),
    M("rev_web", "网页游戏收入", "百万元", "分部"),
    M("gm_web", "网页游戏毛利率", "%", "分部"),
    M("rev_other", "其他收入（分产品）", "百万元", "分部"),
    M("rev_dom", "境内收入", "百万元", "分部"),
    M("gm_dom", "境内毛利率", "%", "分部"),
    M("rev_os", "境外收入", "百万元", "分部"),
    M("gm_os", "境外毛利率", "%", "分部"),
    M("rev_self", "自营收入（分销售模式，仅年报）", "百万元", "分部"),
    M("rev_joint", "联运及其他收入（分销售模式，仅年报）", "百万元", "分部"),
    M("ocf", "经营活动产生的现金流量净额", "百万元", "资产负债与现金"),
    M("cash", "货币资金（期末）", "百万元", "资产负债与现金"),
    M("cl", "合同负债（期末）", "百万元", "资产负债与现金"),
    M("shares", "总股本（资产负债表股本，面值1元/股）", "百万股", "股本"),
]
(OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=1), encoding="utf-8")
for src, fl in facts.items():
    (OUT / f"facts_{src}.json").write_text(json.dumps(fl, ensure_ascii=False, indent=1), encoding="utf-8")
print("facts:", sum(len(v) for v in facts.values()))
print("page-spanning quotes:", spans)
