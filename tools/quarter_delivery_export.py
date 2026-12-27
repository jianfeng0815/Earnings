"""把已通过全量验收的「一家一季」单元导成一份工作簿，并逐格核对本季结果。

用法：
  python -I tools/quarter_delivery_export.py [--quarter 2026Q3] [--out <xlsx>]
  python -I tools/quarter_delivery_export.py --all [--out <xlsx>]
  python -I tools/quarter_delivery_export.py --check <xlsx> [--quarter 2026Q3]
  python -I tools/quarter_delivery_export.py --check-all <xlsx>

流程：备份 parts 与汇总文件 → 把通过验收的单元写入 parts → 合并汇总 →
调用 build_model.py 生成工作簿 → 逐条核对本季数字、要点和批注。
--all 会把所有季度通过的单元一次性写入并逐季核对。
已交付 11 家的 parts 不覆盖；没有汇总文件的公司不进工作簿。
"""
import sys, json, pathlib, re, subprocess, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q
import hy4_pipeline as P
from pipeline_config import Config

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Q.ROOT
CFG = Config()
EX = ROOT / "work/extract"
TEXT = ROOT / "work/text"
BACK = Q.OUT / "_export_backup"
PY = sys.executable


def arg(k, default=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else default


def norm(s):
    return re.sub(r"\s+", "", str(s).replace("−", "-").replace("（", "(")
                  .replace("）", ")").replace("，", ",").replace("％", "%"))


def page_hits(slug, file, quote):
    p = TEXT / slug / file
    if not p.exists(): return []
    t = p.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    pages = {0: t}
    for i in range(1, len(parts) - 1, 2): pages[int(parts[i])] = parts[i + 1]
    nq = norm(quote)
    return [k for k, v in pages.items() if k and nq in norm(v)]


def fix_pages(slug, q, folder):
    """逐字稿的账本页码按字符偏移推算，与物理页可能差一页；批注要指到实际页。"""
    p = EX / slug / "parts" / f"{folder}_{q}.json"
    if not p.exists(): return 0
    arr = json.loads(p.read_text(encoding="utf-8"))
    n = 0
    for x in arr:
        if "transcript" not in str(x.get("file", "")).lower(): continue
        hits = page_hits(slug, x["file"], x.get("quote", ""))
        if x.get("page") not in hits and len(hits) == 1:
            x["page"] = hits[0]; n += 1
    if n: p.write_text(json.dumps(arr, ensure_ascii=False, indent=1), encoding="utf-8")
    return n


def backup(slug, qs):
    b = BACK / slug
    b.mkdir(parents=True, exist_ok=True)
    e = EX / slug
    for name in ("facts.json", "info.json"):
        f = e / name
        if f.exists() and not (b / name).exists():
            (b / name).write_bytes(f.read_bytes())
    pp = e / "parts"
    if pp.exists():
        (b / "parts").mkdir(parents=True, exist_ok=True)
        for q in qs:
            for prefix in ("facts", "info"):
                f = pp / f"{prefix}_{q}.json"
                if f.exists():
                    t = b / "parts" / f.name
                    if not t.exists(): t.write_bytes(f.read_bytes())


def merge(slug):
    """与 validate_extract.py 的 parts 合并逻辑一致，只写汇总，不改 parts。"""
    e = EX / slug; pp = e / "parts"
    if not (pp / "metrics.json").exists(): return False
    fi = sorted(pp.glob("facts_*.json"))
    facts = []
    for f in fi: facts += json.loads(f.read_text(encoding="utf-8"))
    (e / "facts.json").write_text(json.dumps({"metrics": json.loads((pp / "metrics.json").read_text(encoding="utf-8")),
                                             "facts": facts}, ensure_ascii=False, indent=1), encoding="utf-8")
    ips = sorted(pp.glob("info_*.json"))
    if ips:
        items = []
        for f in ips: items += json.loads(f.read_text(encoding="utf-8"))
        (e / "info.json").write_text(json.dumps({"items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    return True


def export(qs, out):
    """一次写齐所有通过验收的季度，合并一次、构建一次、逐季核对。"""
    passed = collections.defaultdict(dict)
    passmap = {}
    for p in sorted(Q.OUT.glob("*/*/delivery.json")):
        d = Q.load(p)
        if d["pass"] and d["quarter"] in qs: passed[d["slug"]][d["quarter"]] = d
        passmap[(d["slug"], d["quarter"])] = d["pass"]
    print("PASS_UNITS", sum(len(v) for v in passed.values()), "COMPANIES", len(passed),
          "QUARTERS", {q: sum(q in v for v in passed.values()) for q in qs}, flush=True)
    applied = collections.defaultdict(list)
    for s, byq in sorted(passed.items()):
        if s in Q.DELIVERED: continue   # 已交付 11 家不覆盖 parts
        backup(s, list(byq))
        for q in sorted(byq):
            if Q.apply(s, q) == 0: applied[s].append(q)
        for q in applied[s]:
            n1, n2 = fix_pages(s, q, "facts"), fix_pages(s, q, "info")
            if n1 or n2: print("PAGE_FIX", s, q, n1, n2, flush=True)
    slugs = [s for s in CFG.companies if (EX / s / "facts.json").exists() and merge(s)]
    print("BUILD_COMPANIES", len(slugs), flush=True)
    cmd = [PY, "-I", "-X", "utf8", str(ROOT / "tools/build_model.py"), str(out)] + slugs
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout or "")[-3000:])
    if r.returncode: print("BUILD_STDERR", (r.stderr or "")[-2000:]); return 1
    return check_all(qs, out, passmap, applied)


def check_all(qs, out, passmap=None, applied_by_slug=None):
    from openpyxl import load_workbook
    wb = load_workbook(out)
    name = {CFG.reg(s)[0]: s for s in CFG.companies}
    if passmap is None:
        passmap = {}
        for p in sorted(Q.OUT.glob("*/*/delivery.json")):
            d = Q.load(p); passmap[(d["slug"], d["quarter"])] = d["pass"]
    if applied_by_slug is None: applied_by_slug = {}
    total, errs, sheets, perq = 0, [], 0, collections.Counter()
    for ws in wb.worksheets[1:]:
        s = name.get(ws.title)
        if not s: errs.append(f"未知工作表 {ws.title}"); continue
        sheets += 1
        for q in qs:
            col = CFG.COL0 + CFG.QS.index(q)
            # 历史 parts 的 Q 列只放当期值，同比基数落在隐藏的 2023 列；
            # 每季验收产生的 parts 一条指标只有一个当期值。
            if passmap.get((s, q)) and q not in applied_by_slug.get(s, []):
                continue
            if s in Q.DELIVERED and q != CFG.QS[-1]:
                continue
            cs = [c for row in ws.iter_rows(min_col=col, max_col=col) for c in row]
            f = EX / s / "parts" / f"facts_{q}.json"
            i = EX / s / "parts" / f"info_{q}.json"
            facts = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
            items = json.loads(i.read_text(encoding="utf-8")) if i.exists() else []
            for x in facts:
                if x.get("restated_in"): continue
                total += 1; perq[q] += 1
                hit = any(isinstance(c.value, (int, float)) and abs(c.value - x["value"]) <= 1e-6 * max(1, abs(x["value"]))
                          and c.comment and x["file"] in c.comment.text for c in cs)
                if not hit: errs.append(f"{s} {q} {x['m']}={x['value']} 未在 {ws.title}!{q} 列找到或批注缺来源")
            for x in items:
                total += 1; perq[q] += 1
                hit = any(isinstance(c.value, str) and x["text"] in c.value and c.comment
                          and ("原文" in c.comment.text or "依据" in c.comment.text) for c in cs)
                if not hit: errs.append(f"{s} {q} 要点未进表或缺批注: {x['text'][:40]}")
    print("CHECK_ALL", {"sheets": sheets, "items_checked": total, "errors": len(errs),
                        "per_quarter": {q: perq[q] for q in qs}}, flush=True)
    for e in errs[:40]: print("  ERR", e, flush=True)
    return 1 if errs else 0


def check(q, out):
    from openpyxl import load_workbook
    wb = load_workbook(out)
    col = CFG.COL0 + CFG.QS.index(q)
    name = {CFG.reg(s)[0]: s for s in CFG.companies}
    total, errs, sheets = 0, [], 0
    for ws in wb.worksheets[1:]:
        s = name.get(ws.title)
        if not s: errs.append(f"未知工作表 {ws.title}"); continue
        sheets += 1
        cs = [c for row in ws.iter_rows(min_col=col, max_col=col) for c in row]
        nums = [c.value for c in cs if isinstance(c.value, (int, float))]
        texts = [str(c.value) for c in cs if isinstance(c.value, str) and not c.value.startswith("=")]
        f = EX / s / "parts" / f"facts_{q}.json"
        i = EX / s / "parts" / f"info_{q}.json"
        facts = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        items = json.loads(i.read_text(encoding="utf-8")) if i.exists() else []
        for x in facts:
            if x.get("restated_in"): continue
            total += 1
            hit = any(isinstance(c.value, (int, float)) and abs(c.value - x["value"]) <= 1e-6 * max(1, abs(x["value"]))
                      and c.comment and x["file"] in c.comment.text for c in cs)
            if not hit: errs.append(f"{s} {x['m']}={x['value']} 未在 {ws.title}!R 列找到或批注缺来源")
        for x in items:
            total += 1
            hit = any(isinstance(c.value, str) and x["text"] in c.value and c.comment
                      and ("原文" in c.comment.text or "依据" in c.comment.text) for c in cs)
            if not hit: errs.append(f"{s} 要点未进表或缺批注: {x['text'][:40]}")
        print("SHEET", s, "R数字", len(nums), "R文本", len(texts), "本季数字", len(facts), "要点", len(items), flush=True)
    print("CHECK", {"sheets": sheets, "items_checked": total, "errors": len(errs)}, flush=True)
    for e in errs[:30]: print("  ERR", e, flush=True)
    return 1 if errs else 0


ARG_Q = arg("--quarter", "2026Q3")
if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check(ARG_Q, pathlib.Path(sys.argv[sys.argv.index("--check") + 1])))
    if "--check-all" in sys.argv:
        sys.exit(check_all(CFG.QS, pathlib.Path(sys.argv[sys.argv.index("--check-all") + 1])))
    allq = CFG.QS if "--all" in sys.argv else [ARG_Q]
    out = pathlib.Path(arg("--out", str(ROOT / "exports" / "游戏行业财报Model_全公司_逐季验收结果.xlsx")))
    sys.exit(export(allq, out))
