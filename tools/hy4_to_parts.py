"""Turn sealed HY4 answers into the existing work/extract/<slug>/parts/ contract.

The two-company trial proved the *answer quality*; this module closes the gap
between the trial's compact answer schema and the delivered workbook's schema:
  facts: period/src -> q/kind/value/file/page/quote (+ restated_in for prior)
  info : evidence[] -> q/file/page/quote (+ basis for 分析)
  metrics.json: an explicit, company-specific metric contract built from the
    official current-quarter rows HY4 actually found (never invented values).

usage: python -I tools/hy4_to_parts.py <slug> <quarter> [--apply]
       python -I tools/hy4_to_parts.py bootstrap <slug> <quarter> --apply
Without --apply it only reports what would be written.
"""
import sys, json, re, pathlib, hashlib
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hy4_pipeline as P
from pipeline_config import Config

sys.stdout.reconfigure(encoding="utf-8")
CFG = Config(); ROOT = P.ROOT; QDIR = P.QDIR
PIT_HINT = re.compile(r"cash|debt|资产|负债|MAU|DAU|user|subscriber|股本|shares|outstanding|期末|余额|player|现金|用户在|用户数", re.I)
SECTION_HINT = [
    ("运营KPI", re.compile(r"MAU|DAU|user|subscriber|玩家|用户|bookings|流水|units", re.I)),
    ("产品", re.compile(r"^seg_.*(game|title|product)|title|product_sales", re.I)),
    ("分部", re.compile(r"^seg_|^gp_|segment|分部", re.I)),
    ("资产负债与现金", re.compile(r"cash|debt|assets|liab|capex|fcf|资产|负债|现金", re.I)),
    ("股本", re.compile(r"shares|treasury|股本|库存股", re.I)),
    ("损益", re.compile(r"^rev|^gp$|^op$|^ni|^net$|^sm$|^ga$|^rd$|^ebitda|^nonifrs|^eps|^gross|^sales", re.I)),
]


def load(slug, quarter):
    d = QDIR / slug / quarter; stem = f"{slug}_{quarter}_"
    return (P.read(d / (stem + "facts.json")), P.read(d / (stem + "info.json")),
            P.read(d / (stem + "facts_sources.json")), P.read(d / (stem + "info_sources.json")),
            P.read(d / (stem + "facts_usage.json")), P.read(d / (stem + "info_usage.json")))


def codes(slug, quarter, task):
    _, src = P.compose(slug, quarter, task, P.load_plan(slug, quarter, task))
    return src["codes"]


def resolve(ref, cmap, files):
    """Map an evidence id to (text file, page) for the delivered citation format.
    Transcript blocks are line ranges in a plain-text file: page=0 means
    'whole document' in validate_extract.py's citation contract."""
    keys = [str(ref)]
    # HY4 sometimes appends the table's column header to a pinned code
    # ("A3 | Balance Sheets | March 31, 2024"); only exact prefixes of pinned
    # codes resolve, so a citation is never guessed from the quoted text.
    m = re.match(r"^([A-Z]\d+|T\d+-\d+)([^\w]|$)", str(ref))
    if m: keys.append(m.group(1))
    x = next((cmap[k] for k in keys if k in cmap), None)
    if x and x["kind"] in ("page", "card"):
        f = x["file"] if x["file"].endswith(".txt") else pathlib.Path(x["file"]).stem + ".txt"
        return f, x.get("page") or 1
    if x and x["kind"] == "lines":
        f = x["file"] if x["file"].endswith(".txt") else pathlib.Path(x["file"]).stem + ".txt"
        return f, 0
    if x and x["kind"] == "document":
        return x.get("text_file", ""), 0
    # unknown code: never fabricate a citation
    return "", None


def to_delivered_value(v):
    """Reproduce the delivered sheets' decimal rounding (metric units), not float drift.

    Their convention is six significant decimals of the converted value, while
    raw always keeps the official full-precision digits. Round with the same
    precision used for the delivered extract, so parse_raw(raw) x factor and
    value agree to the validator's 1e-9 tolerance.
    """
    x = float(v)
    # Keep enough decimals to satisfy parse_raw(raw) x factor; the workbook's
    # number format still controls how many are displayed.
    return float(f"{x:.9f}".rstrip("0").rstrip(".")) if "." in f"{x:.9f}" else x


def sign_raw(raw):
    """Restore source formatting: the delivered format parses (...) as negative."""
    s = str(raw).strip().replace("\u2212", "-")
    return s


def pct_metric_ids(slug):
    """Percent rows are defined by the company's metric contract, not by the quote.
    A revenue quote commonly contains a growth % next to an absolute amount;
    adding '%' to that amount would be wrong."""
    mp = ROOT / "work/extract" / slug / "parts/metrics.json"
    if not mp.exists(): return set()
    return {m["id"] for m in P.read(mp) if "%" in str(m.get("unit", ""))}


def fact_rows(slug, quarter, fa, cmap):
    prevq = f"{int(quarter[:4])-1}{quarter[4:]}"
    metrics = P.read(ROOT / "work/extract" / slug / "parts/metrics.json") if (ROOT / "work/extract" / slug / "parts/metrics.json").exists() else None
    # In the delivered contract, PIT = point-in-time (users, cash, balance-sheet items).
    # Company metric ids for those rows are stable across quarters; use the existing
    # company's own Q3 part file as the authority when available.
    pit_ids = set()
    oldp = ROOT / "work/extract" / slug / "parts" / f"facts_{quarter}.json"
    if oldp.exists():
        pit_ids = {f["m"] for f in P.read(oldp) if f["kind"] == "PIT"}
    out, problems = [], []
    pct_ids = pct_metric_ids(slug)
    for f in fa.get("facts", []):
        m, per = f.get("m"), f.get("period")
        v = P.num(f)
        if not m or per not in ("current", "prior") or v is None:
            problems.append(f"unusable fact {f}"); continue
        v = to_delivered_value(v)
        file, page = resolve(str(f.get("src", "")), cmap, {})
        if not file or not f.get("quote"):
            problems.append(f"no locatable citation for {m}/{per}/{f.get('src')}"); continue
        kind = "PIT" if m in pit_ids or (not metrics and PIT_HINT.search(str(m))) else "Q"
        # Delivered contract: raw keeps the source's parentheses, and
        # parse_raw(raw) * factor == value. HY4's "-digits" is normalized back
        # to parentheses; the factor's magnitude is the unit scale from HY4,
        # its sign is derived from whether the economic sign matches the source.
        raw = str(f["raw"]).strip().replace("\u2212", "-")
        if raw.startswith("-"):
            digits = raw.lstrip("-")
            if "," not in digits and "." not in digits:
                digits = f"{int(digits):,}" if digits.isdigit() else digits
            raw = "(" + digits + ")"
        qnorm = norm_quote(str(f.get("quote", "")))
        if raw and norm_quote(raw) not in qnorm:
            # The delivered contract checks the literal raw against the quote
            # (norm() removes whitespace only, not thousands separators). HY4
            # often emits bare digits where the official table prints commas;
            # restore the exact grouping from the quote, never a guessed format.
            bare = norm_quote(raw.strip("()"), commas=True).replace("%", "")
            for mt in re.finditer(r"\(?\d[\d,]*\.?\d*%?\)?", str(f.get("quote", ""))):
                c = norm_quote(mt.group(), commas=True).strip("()").replace("%", "")
                if c == bare and norm_quote(mt.group()) != norm_quote(raw):
                    digits = mt.group().strip("()")
                    raw = "(" + digits + ")" if raw.startswith("(") else digits
                    break
        pnum = -1 if raw.startswith("(") else 1
        factor = abs(float(f["factor"])) * (1 if (pnum < 0) == (v < 0) else -1)
        # A metric's unit may be '%' while the official table prints the number
        # bare under a '%' column header; only append the glyph when the source
        # itself prints it with the number.
        if m in pct_ids and "%" not in raw:
            cand = raw + "%" if not raw.startswith("(") else raw[:-1] + "%)"
            if norm_quote(cand.strip("()")) in qnorm:
                raw = cand
        # Bandai's "increased to 103.0% year on year" is an index (prior year
        # = 100), not a +103% change. The delivered contract has no index unit;
        # keep the official number, store it as a plain index and let the
        # metric-contract review rename/label it, rather than editing sources.
        row = {"m": m, "q": quarter if per == "current" else prevq, "kind": kind,
               "raw": raw, "factor": factor, "value": v,
               "file": file, "page": page, "quote": f["quote"]}
        if per == "prior": row["restated_in"] = quarter
        out.append(row)
    return out, problems


def norm_quote(q, commas=False):
    s = re.sub(r"\s+", "", str(q).replace("−", "-").replace("（", "(").replace("）", ")").replace("，", ","))
    return s.replace(",", "") if commas else s


def text_pages(fname, slug):
    p = ROOT / "work/text" / slug / fname
    if not p.exists(): return None
    t = p.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    d = {0: t}
    for i in range(1, len(parts) - 1, 2): d[int(parts[i])] = parts[i + 1]
    return d


def locate_quote(fname, slug, page, quote):
    """Return (file, page) where the continuous original line is locatable.
    Textify's unsorted page layout can differ from PyMuPDF sort=True: HY4 may
    cite a continuous row whose line-break position differs in the cache. Try
    the cited page, its neighbour and (only with an exact normalized line) the
    whole file. Never accept a quote that can't be found at all."""
    d = text_pages(fname, slug)
    if d is None: return "", None
    q = norm_quote(quote)
    if not q: return "", None
    for cand in [page, page + 1, page - 1]:
        if cand in d and q in norm_quote(d[cand]): return fname, cand
    lines = [norm_quote(x) for x in re.split(r"[\r\n]+", d[0]) if norm_quote(x)]
    if q in lines:
        # One exact line: find which textify page contains it, if any.
        for k, v in d.items():
            if k and q in norm_quote(v): return fname, k
        return fname, 0
    return "", None


def fix_citation(row, slug):
    """Enforce the delivered 'every number has an ID card' rule at conversion time."""
    q = norm_quote(row["quote"])
    nraw = norm_quote(str(row.get("raw", "")).strip("()"), commas=True)
    if nraw and nraw not in norm_quote(row["quote"], commas=True):
        return row, f"raw not in quote: {row.get('m', row.get('type'))} {row.get('raw')} / {row['quote'][:60]}"
    # PDF font artifacts (private-use apostrophes, zero-width glyphs and
    # decorative column pipes) can turn continuous source text into a different
    # byte string than the model's plain-text quote. The sealed gate already
    # accepts those normalizations on the same cited page; apply the same rule
    # here so a locatable citation is not rejected for a font glyph alone.
    clean = lambda x: re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]", "", x)
    flat = lambda x: re.sub(r"\s+", "", str(x)).replace("\u2212", "-").replace("\u2019", "'").replace("\u2013", "-")
    def body_ok(body):
        # A printed column wraps words with a hyphen plus newline; the model's
        # continuous excerpt has no hyphen. Same pinned page/file/layout column.
        dehy = lambda x: re.sub(r"(?<=[A-Za-z])-(?=\s|$)", "", x)
        for s in (body, body.replace("\u2019", "\x92"), re.sub(r"[|\uff5c]", "", body), dehy(body)):
            if flat(clean(q)) in flat(clean(s)): return True
        q2 = flat(re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", clean(q)))
        b2 = flat(re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", clean(body)))
        return bool(q2) and q2 in b2
    body = text_pages(row["file"], slug)
    if body is not None:
        p = row["page"]
        if p in body and (body_ok(body[p]) or
                          (body_ok(body[p] + body.get(p + 1, "")) and not body_ok(body.get(p + 1, "")))):
            return row, None
        f = next((x for x in (P.RAW / P.CFG.companies[slug]["raw_dir"]).rglob("*")
                  if x.is_file() and x.stem == pathlib.Path(row["file"]).stem and x.suffix.lower() == ".pdf"), None)
        if f and p:
            # Chinese PDF tables print a row continuously in dict order while
            # both sort=True and layout blocks split the label from the values.
            import pymupdf as fitz
            with fitz.open(f) as doc:
                if p <= len(doc) and body_ok(doc[p - 1].get_text(sort=False)): return row, None
    f, p = locate_quote(row["file"], slug, int(row["page"] or 0), row["quote"])
    if f:
        row = dict(row); row["file"] = f; row["page"] = p
        return row, None
    # Multi-column integrated reports interleave columns in the textify cache.
    # Accept only when the same continuous excerpt sits in one PDF layout column
    # on the same cited physical page; never accept a stitched-across-column
    # quote or a different page/file.
    stem = pathlib.Path(row["file"]).stem
    path = next((x for x in (P.RAW / P.CFG.companies[slug]["raw_dir"]).rglob("*")
                 if x.is_file() and x.stem == stem and x.suffix.lower() == ".pdf"), None)
    if path and row["page"]:
        for b in P.pdf_blocks(path, int(row["page"])):
            cleanb = re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]", "", b)
            cleanb = re.sub(r"(?<=[A-Za-z])-(?=\s|$)", "", cleanb)
            if q in norm_quote(cleanb) or q in re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", norm_quote(cleanb)):
                return row, None
    return row, f"quote not locatable in text cache: {row['file']} p{row['page']} {row['quote'][:90]}"


def info_rows(slug, quarter, ia, cmap):
    out, problems = [], []
    for i, it in enumerate(ia.get("items", []), 1):
        ev = it.get("evidence") or []
        if not ev: problems.append(f"info#{i}: no evidence"); continue
        e = ev[0]
        ref, quote = str(e.get("src", "")), e.get("quote", "")
        file, page = resolve(ref, cmap, {})
        if not file or not quote:
            problems.append(f"info#{i}: no locatable citation for {ref}"); continue
        row = {"q": quarter, "type": it.get("type", ""), "text": it.get("text", ""),
               "speaker": it.get("speaker", ""), "file": file, "page": page, "quote": quote}
        if it.get("type") == "分析":
            row["basis"] = [f"{x.get('src','')}: {x.get('quote','')}" for x in ev]
        out.append(row)
    return out, problems


def make_metrics(slug, quarter, rows):
    """Explicit company metric contract, derived from official current-quarter facts."""
    cur = [r for r in rows if r["q"] == quarter and not r.get("restated_in")]
    by = {r["m"]: r for r in cur}
    out = []
    for mid, r in by.items():
        sec = "损益"
        for s, pat in SECTION_HINT:
            if pat.search(mid): sec = s; break
        unit = guess_unit(mid, r, CFG.companies[slug]["currency"])
        out.append({"id": mid, "label": f"{mid}（自动指标合同）", "unit": unit, "section": sec, "calc": None,
                    "source": f"{r['file']} p{r['page']}"})
    return out


def guess_unit(mid, row, ccy):
    raw = str(row["raw"])
    if "%" in raw: return "%"
    scale = {"JPY": "百万日元", "KRW": "百万韩元", "CNY": "百万元", "USD": "百万美元",
             "EUR": "百万欧元", "HKD": "百万港元", "SEK": "百万瑞典克朗", "PLN": "百万兹罗提"}.get(ccy, f"百万{ccy}")
    if PIT_HINT.search(mid) and not re.search(r"cash|debt|资产|负债|现金", mid, re.I): return "百万"
    return scale


def emit(slug, quarter, apply=False):
    fa, ia, fs, ins, fu, iu = load(slug, quarter)
    cf, ci = codes(slug, quarter, "facts"), codes(slug, quarter, "info")
    frows, p1 = fact_rows(slug, quarter, fa, cf)
    irows, p2 = info_rows(slug, quarter, ia, ci)
    for tag, rows in (("facts", frows), ("info", irows)):
        fixed, bad = [], []
        for r in rows:
            r2, e = fix_citation(r, slug)
            if e: bad.append(e)
            else: fixed.append(r2)
        if tag == "facts": frows, p1 = fixed, p1 + bad
        else: irows, p2 = fixed, p2 + bad
    parts = ROOT / "work/extract" / slug / "parts"
    mp = parts / "metrics.json"
    auto_metrics = not mp.exists()
    metrics = P.read(mp) if mp.exists() else make_metrics(slug, quarter, frows)
    ids = {m["id"] for m in metrics}
    p1 += [f"unknown metric {r['m']}" for r in frows if r["m"] not in ids]
    report = {"slug": slug, "quarter": quarter, "facts": len(frows), "info": len(irows),
              "metrics": len(metrics), "auto_metrics": auto_metrics, "problems": p1 + p2,
              "fact_files": sorted({r["file"] for r in frows}),
              "info_files": sorted({r["file"] for r in irows}), "usage": {"facts": fu.get("usage"), "info": iu.get("usage")}}
    d = QDIR / slug / quarter
    P.save(d / "conversion_report.json", report)
    if apply and not (p1 or p2) and not auto_metrics:
        parts.mkdir(parents=True, exist_ok=True)
        P.save(mp, metrics)
        P.save(parts / f"facts_{quarter}.json", frows)
        P.save(parts / f"info_{quarter}.json", irows)
        report["applied"] = True
        P.save(d / "conversion_report.json", report)
    return report


if __name__ == "__main__":
    if sys.argv[1] == "bootstrap":
        slug, quarter = sys.argv[2], sys.argv[3]
        r = emit(slug, quarter, "--apply" in sys.argv)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(emit(sys.argv[1], sys.argv[2], "--apply" in sys.argv), ensure_ascii=False, indent=2))
