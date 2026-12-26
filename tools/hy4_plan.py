"""Build a bounded, pinned evidence plan for any roster company / quarter.

This replaces the hand-written page selection used for the two-company trial.
Only official/exchange sources become fact evidence; third-party transcripts
are locator-only. Pages are ranked by local keyword scores, then trimmed to
fit the proven input budget. No full PDF ever reaches the model.

usage: python -I tools/hy4_plan.py auto <slug> <quarter> [--dry]
       python -I tools/hy4_plan.py report <slug> <quarter>
"""
import sys, re, json, pathlib, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import yaml
import hy4_pipeline as P
from pipeline_config import Config
from hy4_prompts import SYS, derived_info_variant

sys.stdout.reconfigure(encoding="utf-8")
CFG = Config(); ROOT = P.ROOT
FACTS_KW = [
    (8, r"revenue|revenues|net sales|total sales|净收入|收入|营收|营业额|売上高|売上|매출|수익|收入确认"),
    (8, r"gross profit|毛利|売上総利益|매출총이익|bookings|流水|予約販売"),
    (7, r"operating (income|profit|loss)|经营盈利|经营利润|营业利润|営業利益|영업이익|EBITDA"),
    (7, r"net income|net profit|净利润|净利|純利益|당기순이익|profit attributable"),
    (6, r"segment|分部|业务分部|セグメント|부문|business segment|by category|分业务"),
    (6, r"cost of (sales|revenue)|销售成本|成本|売上原価|매출원가"),
    (6, r"selling|marketing|general and administrative|R&D|研发|销售及市场|管理费用|販売費|연구개발|판매비"),
    (5, r"cash and cash equivalents|cash flow|free cash flow|现金|现金流|资产负债|総資産|현금"),
    (5, r"three months|quarter ended|Q[1-4]|3Q26|截至|三个月|季度|四半期|분기"),
    (4, r"DAU|MAU|active users|players|用户|玩家|利用者|이용자|bookings|流水|units sold|销量"),
    (2, r"\d{1,3}(,\d{3}){1,}|\d+\.\d+\s*(billion|million|%)"),
]
INFO_KW = [
    (9, r"DAU|MAU|active users|players|玩家|用户|利用者|이용자|订阅|subscribers"),
    (9, r"launch(ed)?|release|上线|发售|推出|発売|출시|new game|新作|新游戏|タイトル|신작"),
    (8, r"gross receipts|bookings|流水|revenue record|record high|新高|纪录|最高|史上|過去最高|최고"),
    (8, r"roadmap|pipeline|upcoming|coming|计划|即将|预定|予定|예정|test(ing)?|测试|β|beta"),
    (7, r"cross[- ]?platform|互通|multi[- ]?platform|PC|mobile|console|跨平台|マルチ|멀티"),
    (6, r"Q&A|question|analyst|分析师|提问|回答|答|質疑応答|질의"),
    (5, r"strategy|guidance|outlook|战略|指引|展望|戦略|전략|forecast"),
    (4, r"because|due to|driven by|原因|由于|归因|要因|기인|同比|环比|YoY|QoQ"),
]
QA_LINE = re.compile(r"analyst|分析师|提问|question|Q\s*[:：]|質疑|질문|operator|主持人", re.I)
MAX_PAGES = {"facts": 26, "info": 18}
BUDGET = {"facts": 58000, "info": 46000}
MAX_LINE_CHARS = 9000
MAX_TRANSCRIPT_CHARS = 16000

# The trial's info prompt has been proven on the delivered 11-company quality
# bar. For new companies its deterministic version adds explicit length caps;
# any edit creates a new hash and must be reviewed before batch use.
def derived_info_variant_batch():
    s = derived_info_variant()
    return s.replace("每条不超过80字", "每条不超过80字（按字符数计，中英混排含空格与标点）；超长的只保留产品名、数字或事件与直接依据", 1)

SYS_INFO_BATCH = derived_info_variant_batch()


def score(text, kws):
    t = text.lower()
    return sum(w * min(3, len(re.findall(p, t, re.I))) for w, p in kws)


CODES = "ABCDEFGHJKLMNPQRSTUVWXYZ"
def code_for(i):
    assert i < len(CODES), "too many source documents"
    return CODES[i]


def pdf_texts(slug, quarter, cats):
    """Any local official document with a text layer (PDF pages or textify pseudo-pages)."""
    out = []
    for c in cats:
        for f in P.rawdocs(slug, quarter, c):
            try:
                pg = P.pdf_pages(f) if f.suffix.lower() == ".pdf" else P.pages(f.stem + ".txt", slug)
            except Exception:
                continue
            if pg: out.append({"cat": c, "file": f, "stem": f.stem, "pages": pg})
    return out


def transcript_ranges(slug, quarter):
    """Bounded Q&A line windows, never the whole transcript."""
    out = []
    lines_by_stem = {}
    for f in P.qtext(slug, quarter, "transcript"):
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        lines_by_stem[f.stem] = lines
        hits = [i for i, l in enumerate(lines, 1) if QA_LINE.search(l)]
        merged = []
        for h in hits:
            a, z = max(1, h - 2), min(len(lines), h + 13)
            if merged and a <= merged[-1][1] + 3: merged[-1] = (merged[-1][0], max(merged[-1][1], z))
            else: merged.append((a, z))
        # Keep each block bounded. A very long merged window is trimmed to the
        # question neighbourhood rather than sending thousands of lines.
        if merged:
            merged = [(a, min(z, a + 90)) for a, z in merged if z - a >= 2][:8]
            lines_chars = [sum(len(lines[i - 1]) for i in range(a, z + 1)) for a, z in merged]
            out.append({"stem": f.stem, "lines": [list(x) for x in merged], "block_chars": lines_chars})
    # Cap total transcript characters so compose() stays under the proven input budget.
    keep, used = [], 0
    for tr in out:
        lines = lines_by_stem[tr["stem"]]
        ls = []
        for (a, z), c in zip(tr["lines"], tr["block_chars"]):
            if used + c > MAX_TRANSCRIPT_CHARS:
                # keep a bounded tail of the block instead of dropping it entirely
                room = MAX_TRANSCRIPT_CHARS - used
                if room < 500: break
                c = min(c, room)
                n = max(2, int((z - a + 1) * c / max(1, sum(len(lines[i - 1]) for i in range(a, z + 1)))))
                z = min(z, a + n)
                c = sum(len(lines[i - 1]) for i in range(a, z + 1))
            ls.append([a, z]); used += c
        if ls: keep.append({"stem": tr["stem"], "lines": ls})
    return keep


def make_plan(slug, quarter):
    c = CFG.companies[slug]
    factcats = [k for k in ("earnings", "presentation") if CFG.expect(slug, k) and CFG.source_ok(slug, k)]
    docs = pdf_texts(slug, quarter, factcats)
    assert docs, f"no official PDF evidence for {slug}/{quarter}"
    plan = {"quarters": {quarter: {}}}
    report = {"slug": slug, "quarter": quarter, "fact_categories": factcats,
              "locator_only_transcript": CFG.expect(slug, "transcript") and not CFG.source_ok(slug, "transcript"),
              "documents": [{"file": d["file"].name, "pages": len(d["pages"])} for d in docs]}
    for task, kws, cards in (("facts", FACTS_KW, True), ("info", INFO_KW, True)):
        ranked = []
        for di, d in enumerate(docs):
            code = code_for(di)
            for pno, txt in d["pages"].items():
                s = score(txt, kws)
                if s: ranked.append((s, di, pno, txt))
        ranked.sort(key=lambda x: (-x[0], x[1], x[2]))
        picked = {}
        used = 0
        for s, di, pno, txt in ranked:
            if len(picked) >= MAX_PAGES[task] or used + min(len(txt), P.MAX_BLOCK_CHARS) > BUDGET[task]: continue
            picked[(di, pno)] = (s, txt); used += min(len(txt), P.MAX_BLOCK_CHARS)
        srcs = []
        for di, d in enumerate(docs):
            ps = sorted(pno for (dj, pno) in picked if dj == di)
            if not ps: continue
            sel = {"cat": d["cat"], "stem": d["stem"], "code": code_for(di), "pages": ps}
            if cards and P.card_plan(slug, quarter): sel["cards"] = True
            srcs.append(sel)
        if task == "info":
            for i, tr in enumerate(transcript_ranges(slug, quarter)):
                srcs.append({"cat": "transcript", "stem": tr["stem"], "code": "T" if i == 0 else "U", "lines": tr["lines"]})
        assert srcs, f"no evidence selected for {slug}/{quarter}/{task}"
        tmp = {"sources": srcs}
        inp, comp = P.compose(slug, quarter, task, tmp)
        sysv = P.batch_info_variant() if task == "info" else P.batch_facts_variant()
        tmp["input_sha256"] = hashlib.sha256(inp.encode()).hexdigest()
        tmp["system_sha256"] = hashlib.sha256(sysv.encode()).hexdigest()
        tmp["variant"] = "batch_info_final" if task == "info" else "batch_facts_final"
        tmp["generated_by"] = "tools/hy4_plan.py auto"
        plan["quarters"][quarter][task] = tmp
        report[task] = {"input_chars": len(inp), "blocks": len(comp["blocks"]),
                        "files": comp["files"], "top_pages": [(code_for(di), pno, s) for s, di, pno, _ in ranked[:len(picked)]]}
    return plan, report


def plan_one(slug, quarter):
    return make_plan(slug, quarter)


def main(cmd, slug, quarter, dry=False):
    p = ROOT / "registry/evidence_plans" / f"{slug}.yaml"
    d = P.QDIR / slug / quarter
    if cmd == "report":
        print(json.dumps(P.read(d / "plan_report.json"), ensure_ascii=False, indent=2)); return
    if cmd == "all":
        assert slug == "all", "use: hy4_plan.py all all <quarter>"
        ok, skip = [], []
        for s in sorted(CFG.companies):
            try:
                pl, rep = make_plan(s, quarter)
                P.save(P.QDIR / s / quarter / "plan_report.json", rep)
                ok.append((s, rep["facts"]["input_chars"], rep["info"]["input_chars"]))
            except Exception as e:
                skip.append({"slug": s, "reason": str(e)})
        P.save(ROOT / f"work/hy4_batch/plan_coverage_{quarter}.json",
               {"quarter": quarter, "plannable": ok, "blocked": skip})
        print(json.dumps({"plannable": len(ok), "blocked": len(skip), "blocked_slugs": [x["slug"] for x in skip]},
                         ensure_ascii=False, indent=2))
        return
    plan, rep = make_plan(slug, quarter)
    P.save(d / "plan_report.json", rep)
    if not dry:
        old = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {"quarters": {}}
        old.setdefault("quarters", {})[quarter] = plan["quarters"][quarter]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.safe_dump(old, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    # verify the generated plan reproduces the pinned input exactly (written or dry-run form)
    for t in ("facts", "info"):
        inp, _ = P.compose(slug, quarter, t, plan["quarters"][quarter][t])
        assert hashlib.sha256(inp.encode()).hexdigest() == plan["quarters"][quarter][t]["input_sha256"]
        if not dry:
            assert P.load_plan(slug, quarter, t)["input_sha256"] == plan["quarters"][quarter][t]["input_sha256"]


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], "--dry" in sys.argv)
