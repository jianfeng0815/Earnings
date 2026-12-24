"""Intake check, script part: per company x quarter, list files by type, flag size/emptiness anomalies,
scanned PDFs, duplicates, and quarters missing an expected type (based on the company's own pattern).
usage: python -I tools/intake_check.py <slug> [<slug> ...]  -> work/intake/<slug>.json + summary print
"""
import sys, re, json, pathlib, hashlib
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
QS = [f"{y}Q{q}" for y in (2024, 2025, 2026) for q in range(1, 5)][:11]
out_dir = ROOT / "work/intake"; out_dir.mkdir(parents=True, exist_ok=True)
for slug in sys.argv[1:]:
    tdir = ROOT / "work/text" / slug
    rows = defaultdict(lambda: defaultdict(list)); flags = []; hashes = {}
    for f in sorted(tdir.glob("*.txt")):
        m = re.match(r"(\d{4}Q\d)_(earnings|presentation|transcript)_", f.name)
        if not m: continue
        q, cat = m.groups()
        if q not in QS: continue
        t = f.read_text(encoding="utf-8")
        pages = re.split(r"^=== PAGE \d+ ===.*$", t, flags=re.M)[1:]
        empty = sum(1 for p in pages if len(p.strip()) < 80)
        info = {"file": f.name, "chars": len(t), "pages": len(pages), "near_empty_pages": empty}
        rows[q][cat].append(info)
        h = hashlib.md5(re.sub(r"\s+", "", t).encode()).hexdigest()
        if len(t) < 3000: h = h + f.name   # image-only decks share boilerplate text; not real duplicates
        if h in hashes: flags.append(f"{q} 重复文件：{f.name} 与 {hashes[h]} 内容相同")
        hashes[h] = f.name
        if len(t) < 3000: flags.append(f"{q} 文本过短（{len(t)} 字）：{f.name}")
        if pages and empty / len(pages) > 0.3: flags.append(f"{q} 疑似扫描版（{empty}/{len(pages)} 页无文本）：{f.name}")
        # period sanity: look for a year mention matching the quarter's year (or fiscal year)
        y = q[:4]
        head = t[:6000]
        if not re.search(rf"{y}|{int(y)+1}|二[〇零]{y[2]}{y[3]}", head) and cat != "transcript":
            flags.append(f"{q} 前 6000 字未出现 {y}/{int(y)+1} 年份，需人工看首页：{f.name}")
    cats = ["earnings", "presentation", "transcript"]
    have = {c: [q for q in QS if rows[q].get(c)] for c in cats}
    for c in cats:
        if 0 < len(have[c]) < len(QS):
            miss = [q for q in QS if q not in have[c]]
            flags.append(f"{c} 缺 {len(miss)} 季：{','.join(miss)}（该公司其他季度有此类材料）")
    res = {"slug": slug, "matrix": {q: {c: [x["file"] for x in rows[q].get(c, [])] for c in cats} for q in QS},
           "flags": flags}
    (out_dir / f"{slug}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"== {slug}: earnings {len(have['earnings'])}/11, ppt {len(have['presentation'])}/11, transcript {len(have['transcript'])}/11, flags {len(flags)}")
    for fl in flags: print("   ", fl)
