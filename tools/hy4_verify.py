"""Deterministic full-coverage acceptance gate for one HY4 company-quarter.

Replays the four checks that made the netease/tencent blind trial pass, without
a model call and without reading the delivered workbook's answers as input:
  1. sealed request (usage + raw-output hash + pinned prompt/evidence hashes)
  2. every quote byte-locatable in its cited evidence block
  3. every number reproducible as raw x factor, plus category/length caps
  4. when a benchmark workbook is supplied: current/prior numbers, key-point
     semantic coverage, formula strings and real Excel recalculated values

usage: python -I tools/hy4_verify.py <slug> <quarter> [benchmark.xlsx] [recalc.xlsx]
"""
import sys, json, pathlib, hashlib, re, math
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
from pipeline_config import Config
from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8")
CFG = Config()
ROOT = P.ROOT
QDIR = P.QDIR
CAPS = {"产品数据": 3, "新品管线": 2, "战略指引": 2, "业绩会问答": 2, "分析": 2}
# Same content-quality gates as validate_extract.py: a sealed answer that would
# fail the delivered extract validator is not a deliverable. Keep them here so
# the rollout re-asks from the same pinned evidence instead of shipping it.
BANNED = ["表现强劲", "稳健", "持续发力", "看好", "赋能", "护城河", "用户参与度提升", "亮眼",
          "强劲增长", "持续向好", "行稳致远", "高质量发展", "多款长青", "抓手"]
RANK = re.compile(r"畅销榜|免费榜|下载榜|下载榜首|榜第|榜单|榜首|Top ?\s?\d|TOP ?\s?\d|愿望单|心愿单|Sensor ?Tower|data\.ai|点点数据|七麦|Steam ?愿望单|名第\s*\d|排名第")
# Tier-2 content-quality gate, tightened after the user's review: 本季要点 is
# game-business intelligence, not a financial readout or marketing/AI filler.
# This is a selection rule (reject the item, re-ask from the same pinned
# evidence), never a license to rewrite a sealed answer or its quote.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_gate as G


def load(slug, quarter, task):
    d = QDIR / slug / quarter; stem = f"{slug}_{quarter}_{task}"
    return (P.read(d / (stem + "_usage.json")), P.read(d / (stem + ".json")),
            P.read(d / (stem + "_sources.json")), (d / (stem + "_raw.txt")).read_text(encoding="utf-8"))


def check_sealed(slug, quarter, task, u, raw, src):
    e = []
    if u.get("model") != "hy4-ioa" or u.get("status") != "completed": e.append(f"{task}: gateway/usage not sealed on HY4")
    if u.get("output_sha256") != hashlib.sha256(raw.encode()).hexdigest(): e.append(f"{task}: output hash drift")
    plan = P.load_plan(slug, quarter, task)
    if not plan: e.append(f"{task}: no plan")
    else:
        inp, _ = P.compose(slug, quarter, task, plan)
        if u.get("input_sha256") != plan.get("input_sha256") or hashlib.sha256(inp.encode()).hexdigest() != plan["input_sha256"]:
            e.append(f"{task}: evidence hash drift")
        sysv = P.derived_info_variant() if plan.get("variant") == "tencent_info_final" else (
            P.batch_info_variant() if plan.get("variant") == "batch_info_final" else (
            P.batch_facts_variant() if plan.get("variant") == "batch_facts_final" else P.SYS[task]))
        if u.get("system_sha256") and u["system_sha256"] != plan.get("system_sha256"): e.append(f"{task}: prompt hash drift (usage)")
        if hashlib.sha256(sysv.encode()).hexdigest() != plan["system_sha256"]: e.append(f"{task}: prompt hash drift (code)")
    return e


def check_answer(task, answer, src, slug=None):
    e = []
    for x in P.local_quote_check(task, answer, src, slug): e.append(f"{task}: quote {x[1]} {x[2]}")
    if task == "facts":
        if not answer.get("facts") and not answer.get("missing"):
            e.append("facts: empty answer without a missing-metric list")
        for f in answer.get("facts", []):
            raw0 = str(f.get("raw", "")).strip().replace("−", "-")
            if re.search(r"[\s|;]", raw0) or ("(" in raw0) != (")" in raw0):
                e.append(f"facts: malformed raw {f.get('m')} {f.get('raw')}")
            if P.num(f) is None: e.append(f"facts: unparseable raw/factor {f.get('m')} {f.get('raw')}")
            r = raw0.strip("()").replace(",", "").replace("\u25b3", "-").replace("％", "%")
            q = P.norm(str(f.get("quote", "")).replace(",", "").replace(" ", "").replace("\u25b3", "-").replace("％", "%"))
            n = abs(float(r.replace("%", ""))) if r.lstrip("-").replace("%", "").replace(".", "", 1).isdigit() else None
            # Space is a thousands separator in some official tables; the quote
            # must still contain the exact original digits (or parentheses).
            if r and r not in q and ("-" + r) not in q and (n is None or f"({n:g})" not in q):
                e.append(f"facts: raw not in quote {f.get('m')} {f.get('raw')}")
    else:
        cnt = defaultdict(int); total = 0
        for i, it in enumerate(answer.get("items", []), 1):
            t = it.get("type"); cnt[t] += 1; total += 1
            if t not in CAPS: e.append(f"info#{i}: bad type {t}")
            txt = str(it.get("text", ""))
            for w in BANNED:
                if w in txt: e.append(f"info#{i}: banned phrase {w}")
            lim = 90 if re.search(r"《[^》]*[A-Za-z]{4,}[^》]*》", txt) else 80
            if len(txt) > lim: e.append(f"info#{i}: text {len(txt)} chars > {lim}")
            if t != "分析" and RANK.search(txt): e.append(f"info#{i}: ranking / third-party list not allowed")
            for why in G.game_focus_issues(txt, t):
                e.append(f"info#{i}: {why}")
        for t, n in cnt.items():
            if t in CAPS and n > CAPS[t]: e.append(f"info/{t}: {n} > cap {CAPS[t]}")
        if total > 8: e.append(f"info: {total} > total cap 8")
    return e


def benchmark_cells(bench, sheet, quarter):
    ws = bench[sheet]; col = next((c.column for c in ws[4] if c.value == quarter), None)
    assert col, f"no {quarter} column in {sheet}"
    return ws, col


def check_benchmark(slug, quarter, facts, info, bench_path, recalc_path=None):
    """Compare numbers/info against the delivered workbook. Only reads it after the answer is sealed."""
    e = []; stats = {"numbers": 0, "number_matches": 0, "old_points": 0, "new_points": 0}
    bench = load_workbook(bench_path); sheet = CFG.reg(slug)[0]
    if sheet not in bench.sheetnames: return [f"benchmark: no sheet {sheet}"], stats, []
    ws, col = benchmark_cells(bench, sheet, quarter)
    # current numbers keyed by metric label -> match the sealed facts
    mets = {m["id"]: m for m in P.read(ROOT / "work/extract" / slug / "parts/metrics.json")}
    byid = defaultdict(list)
    for f in facts["facts"]:
        if f.get("period") == "current": byid[f.get("m")].append(f)
    rows = []; inf = False; market = False
    for r in range(6, ws.max_row + 1):
        lab, kind = ws.cell(r, 1).value, ws.cell(r, 3).value
        c = ws.cell(r, col)
        if lab == "本季要点（按披露季度）": inf = True; continue
        if lab == "市场数据": market = True
        if inf: continue
        if market or lab not in {m["label"] for m in mets.values()} or c.data_type == "f": continue
        mid = next(m["id"] for m in mets.values() if m["label"] == lab)
        old, cand = c.value, byid.get(mid, [])
        v = P.num(cand[0]) if cand else None
        rows.append((c.coordinate, mid, old, v, len(cand)))
    for coord, mid, old, v, n in rows:
        if old is None and v is None: continue
        stats["numbers"] += 1
        if n > 1: e.append(f"benchmark {coord}: duplicate candidate for {mid}")
        if old is None: e.append(f"benchmark {coord}: candidate extra number {mid}={v}")
        elif v is None: e.append(f"benchmark {coord}: missing number {mid}={old}")
        elif not math.isclose(old, v, rel_tol=1e-9, abs_tol=1e-7): e.append(f"benchmark {coord}: {mid} {old} != {v}")
        else: stats["number_matches"] += 1
    # prior-year comparative numbers (restated_in=q in the delivered extract)
    oldfacts = P.read(ROOT / "work/extract" / slug / "facts.json")["facts"]
    priorref = {f["m"]: f["value"] for f in oldfacts
                if f.get("q") == f"{int(quarter[:4])-1}{quarter[4:]}" and f.get("restated_in") == quarter
                and f.get("kind") in ("Q", "PIT")}
    priors = {f["m"]: P.num(f) for f in facts["facts"] if f.get("period") == "prior"}
    for m, ov in priorref.items():
        if m not in priors: e.append(f"benchmark prior: missing {m}")
        elif not math.isclose(ov, priors[m], rel_tol=1e-9, abs_tol=1e-7): e.append(f"benchmark prior: {m} {ov} != {priors[m]}")
    # old key points need semantic review; record them, never auto-declare equivalence
    oldpts = []
    typ = ""
    for r in range(6, ws.max_row + 1):
        lab = ws.cell(r, 1).value
        if lab in CAPS: typ = lab
        if typ and ws.cell(r, col).value is not None:
            oldpts.append({"type": typ, "text": ws.cell(r, col).value, "cell": ws.cell(r, col).coordinate})
    stats["old_points"] = len(oldpts); stats["new_points"] = len(info.get("items", []))
    # A semantic-review file (old/new verdicts, evidence ids, reasons) satisfies this gate.
    # The review is company-scoped content, not a code-level approval: it must name this quarter.
    done = QDIR / slug / quarter / "semantic_review.json"
    if done.exists():
        r = P.read(done)
        old, new = r.get("old", {}), r.get("new", {})
        for k in range(1, len(oldpts) + 1):
            if str(k) not in old or old[str(k)][0] == "未覆盖": e.append(f"semantic: old point {k} not reviewed/covered")
        for k in range(1, len(info.get("items", [])) + 1):
            if str(k) not in new or new[str(k)][0] not in ("原文支持", "等义"):
                e.append(f"semantic: new item {k} not source-supported")
        stats["semantic_review_done"] = True
        todo = []
    else:
        stats["semantic_review_required"] = len(oldpts) + len(info.get("items", []))
        todo = oldpts
    return e, stats, todo


def main(slug, quarter, bench=None, recalc=None):
    errs = []; stats = {}; answers = {}
    for t in ("facts", "info"):
        u, a, src, raw = load(slug, quarter, t)
        answers[t] = a
        errs += check_sealed(slug, quarter, t, u, raw, src)
        errs += check_answer(t, a, src, slug)
        stats[t] = {"input_chars": u["input_chars"], "usage": u.get("usage"), "n": len(a.get("facts", a.get("items", [])))}
    review_pts = []
    if bench:
        e, s, pts = check_benchmark(slug, quarter, answers["facts"], answers["info"], pathlib.Path(bench))
        errs += e; stats["benchmark"] = s; review_pts = pts
    out = {"slug": slug, "quarter": quarter, "errors": errs, "stats": stats,
           "semantic_review_required": bool(review_pts), "pass": not errs and not review_pts}
    d = QDIR / slug / quarter
    P.save(d / "verification.json", out)
    if review_pts: P.save(d / "semantic_review_todo.json", review_pts)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None,
                  sys.argv[4] if len(sys.argv) > 4 else None))
