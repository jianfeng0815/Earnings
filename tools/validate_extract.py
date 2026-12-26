"""Validate work/extract/<slug>/{facts,info}.json against specs/extract_spec.md.
usage: python -I tools/validate_extract.py <slug> [facts|info|all]
Exit code 0 = no errors. Prints one line per error.
"""
import sys, json, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pipeline_config import Config, RAW
CFG = Config()
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
ONLY = sys.argv[2] if len(sys.argv) > 2 else "all"  # facts | info | all
TEXT = ROOT / "work" / "text" / slug
EXT = ROOT / "work" / "extract" / slug
QS = CFG.QS
QMAIN = CFG.QMAIN
KINDS = {"Q", "YTD6", "YTD9", "YTD12", "PIT"}
SECTIONS = CFG.SECTIONS
TYPES = {"产品数据": 3, "新品管线": 2, "战略指引": 2, "业绩会问答": 2, "分析": 2}
TOTAL_CAP = 8
BANNED = ["表现强劲", "稳健", "持续发力", "看好", "赋能", "护城河", "用户参与度提升", "亮眼", "强劲增长",
          "持续向好", "行稳致远", "高质量发展", "多款长青", "抓手"]
RANK = re.compile(r"畅销榜|免费榜|下载榜|下载榜首|榜第|榜单|榜首|Top ?\s?\d|TOP ?\s?\d|愿望单|心愿单|Sensor ?Tower|data\.ai|点点数据|七麦|Steam ?愿望单|名第\s*\d|排名第")
# One shared 本季要点 content gate with hy4_verify.py: game business only,
# no financial restatement, no marketing vanity, no label-prefix filler.
import content_gate as G
errs = []
def E(msg): errs.append(msg)

_page_cache = {}
def pages(fname):
    if fname not in _page_cache:
        p = TEXT / fname
        if not p.exists():
            _page_cache[fname] = None
        else:
            t = p.read_text(encoding="utf-8")
            parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
            d = {0: t}
            for i in range(1, len(parts) - 1, 2):
                d[int(parts[i])] = parts[i + 1]
            _page_cache[fname] = d
    return _page_cache[fname]

def norm(s):
    # ％ (U+FF05) is a Japanese PDF font encoding of the percent glyph; the
    # delivered raw contract uses ASCII '%'. Normalize only for quote/raw
    # comparison, keeping the evidence quote verbatim as the identity card.
    s = s.replace("\u2212", "-").replace("（", "(").replace("）", ")").replace("，", ",").replace("％", "%")
    return re.sub(r"\s+", "", s)

def check_quote(tag, fname, page, quote):
    pg = pages(fname)
    if pg is None:
        E(f"{tag}: file not found {fname}"); return False
    if not quote:
        E(f"{tag}: empty quote"); return False
    nq = norm(quote)
    body = pg.get(page) if page else pg[0]
    if body is None:
        E(f"{tag}: page {page} not in {fname}"); return False
    if nq in norm(body):
        return True
    # PDF layout columns: textify(sort=True) interleaves two printed columns,
    # so a continuous sentence may only be locatable in one physical column of
    # the same cited page. Accept an exact excerpt of one PDF layout block or
    # of the page's dict-order text; never across pages or documents.
    lig = {"\ue61e": "ff", "\ue61d": "ff", "\ue61f": "ff", "\ue61b": "00",
           "\ue603": "ff", "\ue604": "ff", "\ue61a": "6", "\ue619": "9", "\ue618": "8",
           "\ue617": "7", "\ue616": "6", "\ue615": "5", "\ue614": "4", "\ue613": "3",
           "\ue612": "2", "\ue611": "1", "\ue610": "0", "\ue60f": "9", "\ue60e": "8",
           "\ue60d": "7", "\ue60c": "6", "\ue60b": "5", "\ue60a": "4", "\ue609": "3"}
    clean = lambda x: re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]", "", x)
    flat = lambda x: re.sub(r"\s+", "", str(x)).replace("\u2212", "-").replace("\u2019", "'").replace("\u2013", "-").replace("，", ",").replace("（", "(").replace("）", ")").replace("％", "%").casefold()
    def body_ok(b):
        # Printed columns wrap words with "-\n", or keep the wrap hyphen after
        # whitespace is removed; the continuous citation has no hyphen. A
        # hyphen belonging to the cited sentence stays in both strings.
        dehy = lambda x: re.sub(r"(?<=[A-Za-z])-(?=\s|$|[A-Za-z])", "", re.sub(r"\s+", "", str(x)))
        wrap = lambda x: re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", "-\n", str(x))
        qd = flat(clean(dehy(wrap(nq))))
        for s in (b, b.replace("\u2019", "\x92"), re.sub(r"[|\uff5c]", "", b), dehy(b)):
            if flat(clean(nq)) in flat(clean(s)) or qd in flat(clean(dehy(s))): return True
        q2 = flat(re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", clean(nq)))
        b2 = flat(re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", clean(b)))
        return bool(q2) and q2 in b2
    raw = RAW / CFG.companies[slug]["raw_dir"]
    path = next((x for x in raw.rglob("*") if x.is_file() and x.stem == pathlib.Path(fname).stem
                 and x.suffix.lower() == ".pdf"), None)
    if path and page:
        import pymupdf as fitz
        with fitz.open(path) as doc:
            if page <= len(doc):
                pdfpg = doc[page - 1]
                if body_ok(pdfpg.get_text(sort=False)): return True
                for b in pdfpg.get_text("blocks", sort=True):
                    if body_ok(str(b[4])): return True
    # HTML-derived textify pages use "|" as a column delimiter and private-use
    # glyphs as apostrophes; PDF layout blocks use a different one. Apply the
    # same glyph-only normalization to the same cited physical page as the
    # sealed gate and the parts converter, never across files or pages.
    cleanq = lambda x: re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]|NCSOFT\s+\d{4}-\dQ\s+Page\s+\d+|=?\s*==\s*PAGE\s+\d+\s*===?", "",
                             "".join(lig.get(ch, ch) for ch in x))
    if body_ok(cleanq(body)): return True
    # norm() maps fullwidth comma/parentheses to ASCII for the quote but not
    # for the page body. Compare both sides under the same glyph encoding so
    # an ordinary Chinese PDF's "，" is not mistaken for a missing citation.
    nbody = norm(body)
    if body_ok(nbody): return True
    # Chinese PDF annual-report tables print a whole row continuously in the
    # PDF's dict order while the textify cache (sort=True) interleaves the
    # columns. The sealed gate and the parts converter already accept the
    # same pinned continuous excerpt from the cited physical page's
    # sort=False text; apply the identical PDF-layout rule here.
    if path and page:
        import pymupdf as fitz
        with fitz.open(path) as doc:
            if page <= len(doc) and body_ok(doc[page - 1].get_text(sort=False)): return True
    # allow quote spanning into next page
    nxt = pg.get(page + 1, "") if page else ""
    if page and nq in norm(body + nxt):
        if nq in norm(nxt):
            E(f"{tag}: quote is entirely on page {page + 1}, not {page}")
            return False
        return True
    where = [k for k, v in pg.items() if k and nq in norm(v)]
    E(f"{tag}: quote not found on page {page} of {fname}" + (f" (found on pages {where[:5]})" if where else ""))
    return False

def parse_raw(raw):
    s = str(raw).strip().replace("\u2212", "-").replace(",", "").replace("，", "").replace("\u25b3", "-")
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace("%", "").strip()
    v = float(s)
    return -v if neg else v


# ---------- merge parts (agents may write per-quarter part files) ----------
PARTS = EXT / "parts"
if PARTS.exists():
    if (PARTS / "metrics.json").exists() and ONLY in ("facts", "all"):
        facts = []
        for fp_ in sorted(PARTS.glob("facts_*.json")):
            facts += json.loads(fp_.read_text(encoding="utf-8"))
        (EXT / "facts.json").write_text(json.dumps({"metrics": json.loads((PARTS / "metrics.json").read_text(encoding="utf-8")),
                                                     "facts": facts}, ensure_ascii=False, indent=1), encoding="utf-8")
    ips = sorted(PARTS.glob("info_*.json"))
    if ips and ONLY in ("info", "all"):
        items = []
        for fp_ in ips:
            items += json.loads(fp_.read_text(encoding="utf-8"))
        (EXT / "info.json").write_text(json.dumps({"items": items}, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------- facts ----------
fp = EXT / "facts.json"
if ONLY == "info":
    pass
elif not fp.exists():
    E("facts.json missing")
else:
    F = json.loads(fp.read_text(encoding="utf-8"))
    mets = {}
    for m in F.get("metrics", []):
        for k in ("id", "label", "unit", "section"):
            if k not in m: E(f"metric missing {k}: {m}")
        if m.get("section") not in SECTIONS: E(f"metric {m.get('id')}: bad section {m.get('section')}")
        if m.get("id") in mets: E(f"duplicate metric id {m['id']}")
        mets[m.get("id")] = m
    for m in mets.values():
        c = m.get("calc")
        if c:
            refs = [c.get(k) for k in ("of", "num", "den") if c.get(k)]
            for r in refs:
                if r not in mets: E(f"metric {m['id']}: calc refers to unknown {r}")
            if c.get("type") not in ("yoy", "qoq", "ratio"): E(f"metric {m['id']}: bad calc type")
    seen = {}
    used = set()
    for i, f in enumerate(F.get("facts", [])):
        tag = f"fact#{i} {f.get('m')}/{f.get('q')}/{f.get('kind')}"
        for k in ("m", "q", "kind", "raw", "factor", "value", "file", "page", "quote"):
            if k not in f: E(f"{tag}: missing {k}")
        if f.get("m") not in mets: E(f"{tag}: unknown metric"); continue
        if mets[f["m"]].get("calc"): E(f"{tag}: fact given for calc metric")
        used.add(f["m"])
        if f.get("q") not in QS: E(f"{tag}: quarter out of range")
        if f.get("kind") not in KINDS: E(f"{tag}: bad kind")
        key = (f.get("m"), f.get("q"), f.get("kind"), f.get("restated_in"))
        if key in seen: E(f"{tag}: duplicate of fact#{seen[key]}")
        seen[key] = i
        try:
            rv = parse_raw(f["raw"])
            exp = rv * float(f["factor"])
            if abs(exp - float(f["value"])) > max(1e-9, abs(exp) * 1e-9):
                E(f"{tag}: value {f['value']} != raw {f['raw']} x factor {f['factor']} = {exp}")
        except Exception as ex:
            E(f"{tag}: cannot parse raw/value ({ex})")
        qt = f.get("quote", "")
        rr = str(f.get("raw", "")).strip("()")
        if rr and re.search("[\ue081(]\\s*" + re.escape(rr) + "\\s*[\ue082)]", qt) and float(f.get("value", 0)) > 0 \
                and not str(f.get("m", "")).startswith(("capex", "capx")) and not f.get("sign_ok") \
                and not re.search(r"费用|开支|成本|费|expense|cost|capex|资本开支|S&M|G&A|R&D|支出", mets.get(f.get("m"), {}).get("label", ""), re.I):
            E(f"{tag}: quote shows the number in parentheses (negative) but value is positive; fix sign or set sign_ok=true with a note")
        # Official tables sometimes use a space as the thousands separator
        # ("-2 872"), while the delivered raw contract forbids whitespace and
        # uses comma grouping ("(2,872)"). Compare the digits under the same
        # glyph/separation normalization as the sealed gate and the converter;
        # the value gate above still requires parse_raw(raw) * factor == value.
        compact = lambda x: re.sub(r"[\s,]", "", norm(str(x))).replace("\u2212", "-")
        if check_quote(tag, f.get("file", ""), int(f.get("page", 0) or 0), f.get("quote", "")):
            nraw = compact(f["raw"]).strip("()")
            if nraw and nraw.lstrip("-") not in compact(f["quote"]):
                E(f"{tag}: raw '{f['raw']}' not inside quote")
        fq = str(f.get("file", ""))[:6]
        if f.get("q") in QMAIN and fq != f.get("q") and not f.get("restated_in"):
            # a quarter's own number should come from that quarter's files (Q4 may come from annual report filed as Q4)
            E(f"{tag}: sourced from {fq} file, expected {f.get('q')} file (or set restated_in)")
        if f.get("restated_in") and fq != f.get("restated_in"):
            E(f"{tag}: restated_in {f.get('restated_in')} but file is {fq}")
    for mid, m in mets.items():
        if not m.get("calc") and mid not in used: E(f"metric {mid}: no facts")

# ---------- info ----------
ip = EXT / "info.json"
if ONLY == "facts":
    pass
elif not ip.exists():
    E("info.json missing")
else:
    I = json.loads(ip.read_text(encoding="utf-8"))
    cnt = {}
    texts = {}
    for i, it in enumerate(I.get("items", [])):
        tag = f"info#{i} {it.get('q')}/{it.get('type')}"
        t = it.get("type")
        if t not in TYPES: E(f"{tag}: bad type"); continue
        if it.get("q") not in QMAIN: E(f"{tag}: quarter out of range")
        cnt[(it.get("q"), t)] = cnt.get((it.get("q"), t), 0) + 1
        txt = it.get("text", "")
        if not txt: E(f"{tag}: empty text")
        lim = 90 if re.search(r"《[^》]*[A-Za-z]{4,}[^》]*》", txt) else 80
        if len(txt) > lim: E(f"{tag}: text {len(txt)} chars > {lim}")
        for b in BANNED:
            if b in txt: E(f"{tag}: banned phrase '{b}'")
        if t != "分析" and RANK.search(txt): E(f"{tag}: ranking / third-party list not allowed: '{RANK.search(txt).group()}'")
        for why in G.game_focus_issues(txt, t): E(f"{tag}: {why}")
        nt = norm(txt)
        if nt in texts: E(f"{tag}: duplicate text of {texts[nt]}")
        texts[nt] = tag
        if t == "分析":
            if not it.get("basis"): E(f"{tag}: analysis without basis")
        else:
            fq = str(it.get("file", ""))[:6]
            if fq != it.get("q"): E(f"{tag}: source file quarter {fq} != item quarter")
            check_quote(tag, it.get("file", ""), int(it.get("page", 0) or 0), it.get("quote", ""))
    tot = {}
    for (q, t), n in cnt.items():
        if n > TYPES[t]: E(f"info {q}/{t}: {n} items > cap {TYPES[t]}")
        tot[q] = tot.get(q, 0) + n
    for q, n in tot.items():
        if n > TOTAL_CAP: E(f"info {q}: {n} items > total cap {TOTAL_CAP}")

for e in errs: print("ERR", e)
print(f"{slug}: {len(errs)} errors")
sys.exit(1 if errs else 0)
