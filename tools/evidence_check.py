"""Deterministic, evidence-bound checks for info items.
Replaces open-ended 'judge whether this over-infers' with mechanically decidable predicates.
usage: python -I tools/evidence_check.py <slug> [--dir <extract_dir>] [--json <out>]
"""
import sys, re, json, pathlib, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
extdir = ROOT / "work" / "extract" / slug
outjson = None
if "--dir" in sys.argv:
    extdir = ROOT / sys.argv[sys.argv.index("--dir") + 1]
if "--json" in sys.argv:
    outjson = ROOT / sys.argv[sys.argv.index("--json") + 1]
TEXT = ROOT / "work" / "text" / slug
BANNED = ["表现强劲","稳健","持续发力","看好","赋能","护城河","用户参与度提升","亮眼","强劲增长","持续向好","行稳致远","高质量发展","多款长青","抓手"]
RANK = re.compile(r"畅销榜|免费榜|下载榜|榜第|榜单|榜首|愿望单|心愿单|Sensor ?Tower|data\.ai|点点数据|七麦|名第\s*\d|排名第")
PLAN = re.compile(r"scheduled|will be|will |expect to|expects|planned|target|aims|to be held|to air|予定|予想|見込|計画", re.I)
DONE = re.compile(r"定档|已上线|已发售|已推出|升至|已生效|已发布|已推出|上线了|播出了")
CAUSE = re.compile(r"驱动|带动|归因|因为|所以|导致|促使|拉动|抵消|主因|使得|受益于|受益於|拖累|撑住|推高|支撑")
SOFT = re.compile(r"stable sales|shown stable|one factor|not entirely|potential|possibility|may |might |并非完全没有|因素之一|稳定|潜力|有望", re.I)
STRONG = re.compile(r"放量|主因|抵消|大幅|拉动|驱动|归因|因为|导致|促使|显著")
QEND = {1:3, 2:6, 3:9, 4:12}
FUTURE = re.compile(r"下一次|下季|未来数周|will increase|will be released|is scheduled|计划|预计|定于|将于|将于|展望")
FLAGS = collections.Counter()
def E(kind, ref, detail):
    FLAGS[kind] += 1
    lines.append(f"{kind} {ref}: {detail}")
def norm(s):
    s = s.replace("−","-").replace("（","(").replace("）",")").replace("，",",").replace("’","'").replace("‘","'")
    return re.sub(r"\s+","",s)
lines = []
fp = extdir / "info.json"
if not fp.exists():
    parts = sorted((extdir / "parts").glob("info_*.json")) if (extdir / "parts").exists() else []
    items = []
    for p in parts:
        items += [(p.name, i, x) for i, x in enumerate(json.loads(p.read_text(encoding="utf-8")))]
else:
    items = [(fp.name, i, x) for i, x in enumerate(json.loads(fp.read_text(encoding="utf-8"))["items"])]

def num_tokens(s):
    # Compare semantic numeric values after normalising Chinese 万/亿 and English
    # million/billion/thousand, so "4000万" matches "40 million".
    out = set()
    for n in re.findall(r"\d+(?:\.\d+)?(?:\s*)(万|亿|百万|千|million|billion|thousand)?", s, re.I):
        pass
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(万|亿|百万|千|million|billion|thousand)?", s, re.I):
        v = float(m.group(1)); u = (m.group(2) or "").lower()
        if u == "万": v *= 1e4
        elif u in ("亿",): v *= 1e8
        elif u in ("百万","million"): v *= 1e6
        elif u == "billion": v *= 1e9
        elif u in ("千","thousand"): v *= 1e3
        if v in (1,2,3,4) or 2023 <= v <= 2027: continue
        # normalise to a comparable magnitude string
        out.add(f"{v:.6g}")
    return out

prof_p = ROOT / "registry/profiles" / f"{slug}.md"
prof = prof_p.read_text(encoding="utf-8") if prof_p.exists() else ""

# page cache
cache = {}
def pagetext(fname, page):
    if fname not in cache:
        p = TEXT / fname
        if not p.exists(): cache[fname] = None
        else:
            t = p.read_text(encoding="utf-8")
            parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
            d = {0: t}
            for i in range(1, len(parts)-1, 2): d[int(parts[i])] = parts[i+1]
            cache[fname] = d
    return (cache[fname] or {}).get(page if page else 0, "")

for fn, i, x in items:
    ref = f"{fn}#{i}"
    q, typ, text = x["q"], x["type"], x["text"]
    qt, sp = x.get("quote", ""), x.get("speaker", "") or ""
    # 1 quarter/source consistency
    f = x.get("file", "")
    if f:
        m = re.match(r"(\d{4}Q\d)", f)
        if not m: E("ERR", ref, f"source file has no quarter prefix: {f}")
        elif m.group(1) != q: E("ERR", ref, f"source file quarter {m.group(1)} != item q {q}")
    # 2 quote present on stated page
    if typ != "分析":
        if not qt: E("ERR", ref, "non-analysis item has no quote")
        else:
            body = pagetext(f, int(x.get("page", 0) or 0))
            if body and norm(qt) not in norm(body):
                E("ERR", ref, "quote not on stated page")
    # 3 numeric tokens in text must appear in quote (same-quote coverage)
    if typ != "分析":
        missing = sorted(num_tokens(text) - num_tokens(qt))
        if len(missing) >= 2: E("CHK", ref, f"multiple numbers/dates in text absent from its own quote: {missing}")
    # 4 plan-vs-fact
    if PLAN.search(qt) and DONE.search(text):
        E("ERR", ref, "quote is a plan/future but text states it as done")
    # 5 soft-vs-strong causal upgrade
    if CAUSE.search(text) and SOFT.search(qt) and STRONG.search(text):
        E("CHK", ref, "soft original phrasing + strong causal claim in text")
    # 6 banned / rank / empty talk
    for b in BANNED:
        if b in text: E("ERR", ref, f"banned empty phrase {b}")
    if typ != "分析" and RANK.search(text): E("ERR", ref, "ranking / third-party chart word")
    # 7 speaker
    if sp:
        name = re.sub(r"\s+", " ", sp.split("（")[0].split("(")[0]).strip()
        if re.search(r"Bill Pang|Bill Peng|Bill Tung|Translator|翻译", sp, re.I):
            E("ERR", ref, f"speaker is a translator: {sp}")
        if prof and name and name not in prof and name.split()[-1] not in prof:
            E("CHK", ref, f"speaker {name} not in profile people table")
        if qt and name and len(name) > 1:
            # Latin name: must appear in quote or same page (as speaker label)
            if re.fullmatch(r"[A-Za-z .'\-]+", name):
                body = pagetext(f, int(x.get("page", 0) or 0))
                if name.split()[-1] not in qt and name.split()[-1] not in body:
                    E("CHK", ref, f"speaker last name not in quote or page: {name}")
    # 8 basis with location
    if typ == "分析":
        bs = x.get("basis", "")
        s = bs if isinstance(bs, str) else json.dumps(bs, ensure_ascii=False)
        if not s: E("ERR", ref, "analysis without basis")
        elif not re.search(r"\.txt|p\d|\d{4}Q\d", s): E("CHK", ref, "basis has no file/page locator (legacy format)")
        if FUTURE.search(s) or FUTURE.search(text): E("CHK", ref, "analysis basis/text contains future or next-quarter event")
    # 9 cross-quarter near duplicates (same product, same numbers, no update)
    for fn2, j, y in items:
        if fn2 == fn and j == i: continue
        if y["q"] == q: continue
        a, b = text, y["text"]
        common = num_tokens(a) & num_tokens(b)
        from difflib import SequenceMatcher
        r = SequenceMatcher(None, a, b).ratio()
        same_prod = x.get("product") and x.get("product") == y.get("product")
        if r > 0.62 or (same_prod and len(common) >= 2):
            E("CHK", ref, f"near-duplicate with {fn2}#{j} ({y['q']}) ratio={r:.2f} common={sorted(common)[:4]}")
            break

print(f"{slug} ({extdir.relative_to(ROOT)}): {len(items)} items, {sum(FLAGS.values())} flags")
for k, v in FLAGS.most_common(): print(f"  {k}: {v}")
if outjson:
    outjson.write_text(json.dumps({"items": len(items), "flags": dict(FLAGS), "lines": lines}, ensure_ascii=False, indent=1), encoding="utf-8")
else:
    print("\n".join(lines))
