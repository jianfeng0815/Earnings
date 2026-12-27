"""Put the fully read and checked 本季要点 into a new candidate workbook.

This is the last step of the full-corpus pass. It does not touch any
delivered workbook: everything is written to work/ and the new file is a
candidate that must pass the same complete check as the delivered model.

Usage: python -I tools/full_export.py [--check-only]
"""
import sys, json, pathlib, re, shutil, subprocess, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_highlights as H
import full_highlights_run as R
import content_gate as G

ROOT = H.ROOT
TEXT = ROOT / "work/text"
OUT = H.OUT
PARTS = ROOT / "work/extract"
TMP = ROOT / "work/hy4_batch/rollout_all/_tier2_build"
BACKUP = ROOT / "work/hy4_batch/rollout_all/_info_parts_backup_full_corpus"
TYPES = {"产品数据": 3, "新品管线": 2, "战略指引": 2, "业绩会问答": 2, "分析": 2}
TOTAL_CAP = 8
BANNED = ["表现强劲", "稳健", "持续发力", "看好", "赋能", "护城河", "用户参与度提升", "亮眼", "强劲增长",
          "持续向好", "行稳致远", "高质量发展", "多款长青", "抓手"]
RANK = re.compile(r"畅销榜|免费榜|下载榜|下载榜首|榜第|榜单|榜首|Top ?\s?\d|TOP ?\s?\d|愿望单|心愿单|Sensor ?Tower|data\.ai|点点数据|七麦|Steam ?愿望单|名第\s*\d|排名第")
QMAIN = None


def norm(s, glyphs=False):
    s = str(s).replace("\u2212", "-").replace("（", "(").replace("）", ")").replace("，", ",").replace("％", "%")
    # PDF ligatures are one printed glyph for two letters; the published
    # checker already maps them on the page body. Apply the same map to quotes.
    s = s.translate(str.maketrans({"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl",
                                   "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st",
                                   "\ufb06": "st", "\u2019": "'", "\u2013": "-"}))
    s = re.sub(r"\s+", "", s)
    # Zero-width characters are PDF/HTML layout artifacts, not text; the
    # published checker ignores them on the page body, so compare both sides
    # the same way. Evidence quotes themselves stay verbatim.
    return re.sub(r"[\u200b-\u200d\ufeff]", "", s) if glyphs else s


def transcript_page(slug, fname, quote):
    """Physical page where a transcript quote actually starts.

    The 9000-character transcript block can span several printed pages, so the
    block's own page (its first line) is not necessarily the quote's page.
    Find the page whose own text contains the start of the quote. Transcripts
    without printed page markers are one physical page; the published checker
    treats their whole text as page 0.
    """
    p = TEXT / slug / fname
    raw = p.read_text(encoding="utf-8", errors="replace")
    if not re.search(r"^=== PAGE \d+ ===", raw, flags=re.M):
        return 0
    lines = raw.splitlines(keepends=True)
    d = page_body(slug, fname, 0)[1]
    nq = norm(quote, True)
    # Successful candidates always quote one continuous 30-600 character
    # excerpt. Use the longest printable prefix that is actually present on a
    # single page, so hyphen wraps and doubled spaces cannot hide its page.
    for cut in (120, 90, 60, 40):
        prefix = nq[:cut]
        if len(prefix) < 20:
            break
        hit = next((pg for pg in sorted(k for k in d if k)
                    if prefix in norm(d[pg], True)), None)
        if hit is not None:
            return hit
    kept = [(i, l) for i, l in enumerate(lines) if not l.startswith("=== PAGE ")]
    merged = "".join(l for _, l in kept)
    chars, idxs = [], []
    for i, ch in enumerate(merged):
        if not ch.isspace() and ch not in "\u200b\u200c\u200d\ufeff":
            chars.append(ch.lower()); idxs.append(i)
    nq = re.sub(r"[\u200b\u200c\u200d\ufeff\s]+", "", norm(quote)).lower()
    pos = "".join(chars).find(nq[:60])
    if pos < 0:
        return None
    offset = idxs[pos]
    used, pg = 0, 1
    for l in lines:
        if l.startswith("=== PAGE "):
            try: pg = int(l.split("===")[1].strip().split()[1])
            except Exception: pass
            continue
        used += len(l)
        if used > offset: return pg
    return pg


def page_body(slug, fname, pg):
    p = TEXT / slug / fname
    raw = p.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", raw, flags=re.M)
    if len(parts) == 1:
        return raw, {0: raw, 1: raw}
    d = {0: parts[0]}
    for i in range(1, len(parts) - 1, 2): d[int(parts[i])] = parts[i + 1]
    return d.get(pg, ""), d


def select(slug, q, items):
    """Apply the same published content rules, in importance order."""
    out, seen, stat = [], set(), collections.Counter()
    cnt = collections.Counter()
    for it in items:
        t, qtext = str(it.get("type", "")), str(it.get("text", ""))
        quote, file = str(it.get("quote", "")), str(it.get("file", ""))
        stat["input"] += 1
        if t not in TYPES or t == "分析": stat["drop_type_or_analysis"] += 1; continue
        if not qtext or not quote or not file: stat["drop_empty"] += 1; continue
        lim = 90 if re.search(r"《[^》]*[A-Za-z]{4,}[^》]*》", qtext) else 80
        if len(qtext) > lim: stat["drop_long"] += 1; continue
        if any(b in qtext for b in BANNED): stat["drop_banned"] += 1; continue
        if RANK.search(qtext): stat["drop_rank"] += 1; continue
        if G.game_focus_issues(qtext, t): stat["drop_game_focus"] += 1; continue
        if file[:6] != q: stat["drop_wrong_quarter"] += 1; continue
        n = norm(qtext)
        if n in seen: stat["drop_duplicate"] += 1; continue
        if cnt[t] >= TYPES[t] or len(out) >= TOTAL_CAP: stat["drop_cap"] += 1; continue
        # Fix the physical page before the published quote check: a transcript
        # block can span several printed pages.
        pg = it.get("page", 0)
        if "transcript" in file:
            found = transcript_page(slug, file, quote)
            if found is not None:
                pg = found
        body, d = page_body(slug, file, pg)
        nq, nb = norm(quote, True), norm(body, True)
        # A transcript without printed page markers is one physical page (0);
        # there is no next page to span into.
        nxt = norm(page_body(slug, file, int(pg) + 1)[0], True) if pg else ""
        if nq not in nb:
            # A quote may begin on one page and continue onto the next; the
            # published rule accepts that, but never a quote wholly elsewhere.
            if nq not in nb + nxt or nq in nxt:
                stat["drop_quote_not_on_page"] += 1; continue
        x = {"q": q, "type": t, "text": qtext, "speaker": str(it.get("speaker", "") or ""),
             "file": file, "page": pg, "quote": quote}
        if x["speaker"] and x["speaker"] not in x["text"]:
            x["text"] += f"（{x['speaker']}）"
            if len(x["text"]) > lim: stat["drop_long"] += 1; continue
        out.append(x); seen.add(n); cnt[t] += 1
    stat["kept"] = len(out)
    return out, dict(stat)


def main():
    check_only = "--check-only" in sys.argv
    pairs = R.pairs()
    have = [(s, q) for s, q in pairs if (OUT / s / q / "final_items.json").exists()]
    print("final item files", len(have), "of", len(pairs), flush=True)
    allitems, stats = {}, collections.Counter()
    for s, q in have:
        items = json.loads((OUT / s / q / "final_items.json").read_text(encoding="utf-8"))
        out, st = select(s, q, items)
        allitems[(s, q)] = out
        for k, v in st.items(): stats[k] += v
    print("selection", json.dumps(dict(stats), ensure_ascii=False), flush=True)
    if check_only: return
    # Back up the old tier-2 info parts once, then write the selected items.
    for s in sorted({s for s, _ in pairs}):
        src = PARTS / s / "parts"
        dst = BACKUP / s
        if src.exists() and not dst.exists():
            dst.mkdir(parents=True, exist_ok=True)
            for p in src.glob("info_*.json"): shutil.copy(p, dst / p.name)
    for (s, q), items in allitems.items():
        d = PARTS / s / "parts"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"info_{q}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    # Full published validation for every company (not a sample).
    errs = {}
    for s in sorted({s for s, _ in pairs}):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/validate_extract.py", s, "all"],
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        bad = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith("ERR ")]
        if bad: errs[s] = bad
    print("validate errors", json.dumps(errs, ensure_ascii=False)[:4000], flush=True)
    if errs: raise SystemExit("published validation failed; no workbook published")
    out = TMP / "full_corpus_candidate.xlsx"
    slugs = sorted({s for s, _ in pairs})
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "tools/tier2_build.py", str(out)] + slugs,
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
    if r.returncode: raise SystemExit("build failed")
    print("candidate", out, flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
