"""Full-coverage intake check for the 46-company HY4 pipeline.

usage: python -I tools/intake_check.py <slug> [<slug> ...]  -> work/intake/<slug>.json + summary print
Reads the roster/quarter window from tools/pipeline_config.py, the local raw_docs
cache, and work/text. Reports every (quarter x expected material type) hole,
including the case where a whole category is missing (the old script stayed
silent in that case). Never claims anything about cloud/official publication
status: a missing category is a local coverage gap until proven otherwise.
"""
import sys, re, json, pathlib, hashlib
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pipeline_config import Config, CATS, RAW
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = Config(); QS = CFG.QMAIN
out_dir = ROOT / "work/intake"; out_dir.mkdir(parents=True, exist_ok=True)


def quarter_of(name):
    m = re.match(r"(\d{4}Q\d)_", name)
    return m.group(1) if m and m.group(1) in QS else None


def category_of(name):
    m = re.match(r"\d{4}Q\d_(earnings|presentation|transcript)", name, re.I)
    return m.group(1) if m else None


for slug in sys.argv[1:]:
    if slug not in CFG.companies:
        print(f"== {slug}: NOT IN ROSTER"); continue
    tdir = ROOT / "work/text" / slug
    rdir = RAW / CFG.companies[slug]["raw_dir"]
    rows = defaultdict(lambda: defaultdict(list)); raw = defaultdict(lambda: defaultdict(list))
    flags = []; hashes = {}
    for f in sorted(tdir.glob("*.txt")):
        q, cat = quarter_of(f.name), category_of(f.name)
        if not q or not cat: continue
        t = f.read_text(encoding="utf-8", errors="replace")
        pages = re.split(r"^=== PAGE \d+ ===.*$", t, flags=re.M)[1:]
        empty = sum(1 for p in pages if len(p.strip()) < 80)
        rows[q][cat].append({"file": f.name, "chars": len(t), "pages": len(pages), "near_empty_pages": empty})
        h = hashlib.md5(re.sub(r"\s+", "", t).encode()).hexdigest()
        if len(t) < 3000: h = h + f.name   # image-only decks share boilerplate text; not real duplicates
        if h in hashes: flags.append(f"{q} 重复文件：{f.name} 与 {hashes[h]} 内容相同")
        hashes[h] = f.name
        if len(t) < 3000: flags.append(f"{q} 文本过短（{len(t)} 字）：{f.name}")
        if pages and empty / len(pages) > 0.3: flags.append(f"{q} 疑似扫描版（{empty}/{len(pages)} 页无文本）：{f.name}")
        y = q[:4]; head = t[:6000]
        if not re.search(rf"{y}|{int(y)+1}|二[〇零]{y[2]}{y[3]}", head) and cat != "transcript":
            flags.append(f"{q} 前 6000 字未出现 {y}/{int(y)+1} 年份，需人工看首页：{f.name}")
    if rdir.exists():
        for f in sorted(rdir.rglob("*")):
            if not f.is_file(): continue
            q, cat = quarter_of(f.name), category_of(f.name)
            if not q or not cat: continue
            raw[q][cat].append({"file": f.name, "bytes": f.stat().st_size})
    else:
        flags.append(f"本地原文目录不存在：{rdir}")
    # registry says which types this company should have; a wholly absent category MUST be flagged
    expected = [c for c in CATS if CFG.expect(slug, c)]
    have = {c: [q for q in QS if rows[q].get(c)] for c in CATS}
    missing = {}
    for c in expected:
        miss_raw = [q for q in QS if not raw[q].get(c)]
        miss_txt = [q for q in QS if not rows[q].get(c)]
        missing[c] = {"quarters_without_raw": miss_raw, "quarters_without_text": miss_txt}
        if miss_raw: flags.append(f"{c} 本地原文缺 {len(miss_raw)} 季：{','.join(miss_raw)}")
        if miss_txt: flags.append(f"{c} 文本缺 {len(miss_txt)} 季：{','.join(miss_txt)}")
    for c in CATS:
        if not CFG.expect(slug, c) and have[c]:
            flags.append(f"{c} 名册未登记该类型，但本地有文本：{','.join(have[c])}（需核对来源）")
    fact_sources = {c: CFG.source_ok(slug, c) for c in CATS}
    res = {"slug": slug, "period": [QS[0], QS[-1]],
           "expected_categories": expected, "fact_sources": fact_sources,
           "text": {q: {c: [x["file"] for x in rows[q].get(c, [])] for c in CATS} for q in QS},
           "raw": {q: {c: [x["file"] for x in raw[q].get(c, [])] for c in CATS} for q in QS},
           "missing": missing, "flags": flags}
    (out_dir / f"{slug}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"== {slug}: " + ", ".join(f"{c} {len(have[c])}/{len(QS)}" + ("" if c in expected else " (未登记)")
                                     for c in CATS) + f", flags {len(flags)}")
    for fl in flags[:12]: print("   ", fl)
    if len(flags) > 12: print(f"    ... {len(flags)-12} more in work/intake/{slug}.json")
