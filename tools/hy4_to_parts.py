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
        # parse_raw(raw) * factor == value. That makes raw's parentheses the
        # authoritative economic sign: a negative prior comparative must stay
        # negative no matter which sign HY4 put in its factor (HY4 sometimes
        # emits factor=-1 alongside "(173)", i.e. a double negation). The
        # factor's magnitude stays the pinned unit scale; its sign is only
        # used to reconcile a hyphen "-digits" with the source's parentheses.
        raw = str(f["raw"]).strip().replace("\u2212", "-")
        # Some official tables use a space as the thousands separator and a
        # leading '-' for negatives ("Income tax 10 450 -2 872"). The sealed
        # answer writes those digits contiguous ("-2872"), which is already
        # a literal excerpt of the quote once whitespace is ignored. Keep that
        # raw form (the delivered contract forbids whitespace in raw) rather
        # than turning the source's hyphen into invented parentheses.
        spaced_hyphen = False
        if raw.startswith("-") and "," not in raw and " " not in raw:
            d = raw.lstrip("-")
            spaced = f"{int(d):,}".replace(",", " ") if d.isdigit() else None
            if spaced and re.search(r"(?<![\d\-])-?\s?" + re.escape(spaced) + r"(?!\d)", str(f.get("quote", ""))):
                spaced_hyphen = True
        qnorm = norm_quote(str(f.get("quote", "")))
        # A hyphen "-digits" in the sealed answer is the same number as the
        # official table's "(2,872)". Restore the exact source
        # grouping/sign glyph from the quote, never a guessed format.
        if raw.startswith("-") and not spaced_hyphen:
            digits = raw.lstrip("-")
            if "," not in digits and "." not in digits:
                digits = f"{int(digits):,}" if digits.isdigit() else digits
            raw = "(" + digits + ")"
        qnorm = norm_quote(str(f.get("quote", "")))
        # If the page prints "-  (879)" (sign and parentheses split across
        # layout lines) the digits in parentheses ARE the same negative number;
        # restore the exact source grouping/sign glyph from the quote itself.
        # Never guess a format: only an exact parenthesized match on this quote.
        if raw and norm_quote(raw) not in qnorm:
            bare = norm_quote(raw.strip("()"), commas=True).replace("%", "")
            for mt in re.finditer(r"-?\s?\(?\d[\d, ]*\.?\d*%?\)?", str(f.get("quote", ""))):
                c = norm_quote(mt.group(), commas=True).strip("()").replace("%", "").lstrip("-")
                if c == bare:
                    hit = mt.group().strip()
                    paren = raw.startswith("(") or hit.startswith("(")
                    digits = hit.strip("()").lstrip("-").strip().replace(" ", ",")
                    raw = ("(" + digits + ")") if paren else digits
                    break
        # When the sealed raw has no negative glyph but its factor is negative,
        # the official table prints the number in parentheses ("US$(225.3)").
        # Restore THAT exact source form, not an invented sign: the pinned quote
        # must literally contain the parenthesized digits.
        if float(f["factor"]) < 0 and not raw.startswith(("(", "-", "\u25b3")):
            paren_match = re.search(r"\(" + re.escape(raw) + r"\)", str(f.get("quote", "")))
            if paren_match: raw = paren_match.group()
        # '(-32)' is official source notation for a negative number; HY4 may
        # carry that sign again in a negative factor. Keep the source's own
        # parentheses as the sign, normalize only the factor's magnitude.
        # Japanese official tables print negatives with △ (triangle minus)
        # instead of parentheses. Keep that exact source glyph in raw; the
        # delivered contract's parse_raw understands it as the negative sign.
        pnum = -1 if raw.startswith(("(", "-", "\u25b3")) else 1
        # value comes from P.num, which already multiplies HY4's signed factor;
        # undo only that factor's sign, so the source's parentheses decide sign.
        v = abs(v) * pnum
        factor = abs(float(f["factor"]))
        # A metric's unit may be '%' while the official table prints the number
        # bare under a '%' column header; only append the glyph when the source
        # itself prints it with the number.
        # Japanese PDFs print ％ (U+FF05) for the percent unit. It is a font
        # encoding of the same glyph, not a different unit: keep it in the
        # quote (the "identity card"), store ASCII '%' in raw so the delivered
        # parse_raw/value contract stays usable.
        if "％" in raw:
            raw = raw.replace("％", "%")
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
        if per == "prior":
            # A 2023Q1 report's prior-year comparative is 2022Q1, outside the
            # workbook window (2023Q1 is the folded YoY base). It has no column
            # and no original value to restate; dropping it is honest, widening
            # the window or inventing a 2022 row is not.
            if row["q"] not in CFG.QS:
                continue
            row["restated_in"] = quarter
        out.append(row)
    return out, problems


def norm_quote(q, commas=False):
    s = re.sub(r"\s+", "", str(q).replace("−", "-").replace("（", "(").replace("）", ")").replace("，", ","))
    # ％ (U+FF05) is the same percent glyph in a Japanese PDF font encoding.
    # Normalize it only when comparing quotes/numbers, never in the stored
    # evidence quote itself.
    s = s.replace("％", "%")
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
    qnorm = norm_quote(row["quote"], commas=True)
    if nraw and nraw not in qnorm:
        # The table may print the sign and the parenthesized digits on separate
        # layout lines ("-\n(879\n)"). Still the same number on the same quote;
        # accept the exact digits, including their printed sign glyph, nowhere else.
        paren = re.search(r"\(" + re.escape(nraw.lstrip("-")) + r"\)", qnorm)
        if not (paren or (nraw.startswith("-") and nraw.lstrip("-") in qnorm)):
            return row, f"raw not in quote: {row.get('m', row.get('type'))} {row.get('raw')} / {row['quote'][:60]}"
    # PDF font artifacts (private-use apostrophes, zero-width glyphs and
    # decorative column pipes) can turn continuous source text into a different
    # byte string than the model's plain-text quote. The sealed gate already
    # accepts those normalizations on the same cited page; apply the same rule
    # here so a locatable citation is not rejected for a font glyph alone.
    # Private-use glyphs in embedded PDF fonts encode ordinary Latin ligatures
    # ("a\ue61eected" is "affected") and even digits in chart tables. Map them
    # back only when locating the continuous excerpt on the same cited page;
    # the stored evidence quote is never rewritten. Same rule as P.quote_ok.
    lig = {"\ue61e": "ff", "\ue61d": "ff", "\ue61f": "ff", "\ue61b": "00",
           "\ue603": "ff", "\ue604": "ff", "\ue61a": "6", "\ue619": "9", "\ue618": "8",
           "\ue617": "7", "\ue616": "6", "\ue615": "5", "\ue614": "4", "\ue613": "3",
           "\ue612": "2", "\ue611": "1", "\ue610": "0", "\ue60f": "9", "\ue60e": "8",
           "\ue60d": "7", "\ue60c": "6", "\ue60b": "5", "\ue60a": "4", "\ue609": "3"}
    cleanq = lambda x: re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]|NCSOFT\s+\d{4}-\dQ\s+Page\s+\d+|=?\s*==\s*PAGE\s+\d+\s*===?", "",
                             "".join(lig.get(ch, ch) for ch in x))
    clean = cleanq
    # fix_citation's q has already gone through norm_quote (which maps fullwidth
    # comma/parentheses/percent to ASCII) while the page body has not. Compare
    # both sides under the same glyph encoding, as P.quote_ok does for raw
    # quotes; otherwise a Chinese PDF's "，" can never match its own quote.
    flat = lambda x: re.sub(r"\s+", "", str(x)).replace("\u2212", "-").replace("\u2019", "'").replace("\u2013", "-").replace("，", ",").replace("（", "(").replace("）", ")").replace("％", "%").casefold()
    def body_ok(body):
        # A printed column wraps words with a hyphen plus newline; the model's
        # continuous excerpt has no hyphen. Same pinned page/file/layout column.
        dehy = lambda x: re.sub(r"(?<=[A-Za-z])-(?=\s|$|[A-Za-z])", "", re.sub(r"\s+", "", str(x)))
        wrap = lambda x: re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", "-\n", str(x))
        qd = flat(clean(dehy(wrap(q))))
        for s in (body, body.replace("\u2019", "\x92"), re.sub(r"[|\uff5c]", "", body), dehy(body)):
            if flat(clean(q)) in flat(clean(s)) or qd in flat(clean(dehy(s))): return True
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
    # The sealed gate can also locate the citation in a PDF layout column on
    # the cited page. Conversion must use the same rule before attempting to
    # relocate the citation to another page; otherwise a valid pinned quote
    # becomes "quote not locatable in text cache" and its info row is dropped.
    stem = pathlib.Path(row["file"]).stem
    path = next((x for x in (P.RAW / P.CFG.companies[slug]["raw_dir"]).rglob("*")
                 if x.is_file() and x.stem == stem and x.suffix.lower() == ".pdf"), None)
    if path and row["page"]:
        for b in P.pdf_blocks(path, int(row["page"])):
            if body_ok(b): return row, None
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
    if quarter not in CFG.QMAIN:
        # The delivered workbook's 2023 columns are the folded YoY base: numbers
        # only, never 本季要点. Keep the sealed base-year answer as evidence of
        # coverage; emitting those items would break the workbook contract.
        irows, p2 = [], []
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
        if quarter not in CFG.QMAIN: report["base_year_info_sealed"] = True
        P.save(d / "conversion_report.json", report)
    return report


if __name__ == "__main__":
    if sys.argv[1] == "bootstrap":
        slug, quarter = sys.argv[2], sys.argv[3]
        r = emit(slug, quarter, "--apply" in sys.argv)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(emit(sys.argv[1], sys.argv[2], "--apply" in sys.argv), ensure_ascii=False, indent=2))
