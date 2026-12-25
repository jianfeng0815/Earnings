"""Build a self-contained evidence pack per info item for cheap checking.
usage: python -I tools/build_evidence_packs.py <slug> <info.json path> <outdir>
Each pack = one JSON file with text, quote, same-page original text, same-product
neighbour-quarter items, and relevant profile name/person entries.
"""
import sys, json, pathlib, re, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug, infopath, outdir = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)
TEXT = ROOT / "work" / "text" / slug
items = json.loads(infopath.read_text(encoding="utf-8"))
items = items["items"] if isinstance(items, dict) else items
prof_p = ROOT / "registry/profiles" / f"{slug}.md"
prof = prof_p.read_text(encoding="utf-8") if prof_p.exists() else ""
cache = {}
def pages(fname):
    if fname not in cache:
        p = TEXT / fname
        if not p.is_file(): cache[fname] = {}
        else:
            t = p.read_text(encoding="utf-8")
            parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
            d = {0: t}
            for i in range(1, len(parts)-1, 2): d[int(parts[i])] = parts[i+1]
            cache[fname] = d
    return cache[fname]

def ctx(fname, page, quote, width=1800):
    body = pages(fname).get(page if page else 0, "")
    if not body: return ""
    q = re.sub(r"\s+", "", quote)
    b = re.sub(r"\s+", "", body)
    if q and q in b:
        pos = b.index(q)
        return b[max(0, pos-width): min(len(b), pos+len(q)+width)]
    return b[:2*width]

def quarter_ctx(q, width=1300):
    """Analysis items have no file/quote; give them this quarter's source pages."""
    qfiles = sorted(TEXT.glob(f"{q}_*"))
    out = []
    for p in qfiles:
        t = p.read_text(encoding="utf-8")
        parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
        if len(parts) > 1:
            for i in range(1, len(parts)-1, 2):
                out.append([p.name, int(parts[i]), re.sub(r"\s+", "", parts[i+1])[:2*width]])
        else:
            out.append([p.name, 0, re.sub(r"\s+", "", t)[:2*width]])
    return out

names = set(re.findall(r"《([^》]+)》", " ".join(x["text"] for x in items)))
nametable = [l.strip() for l in prof.splitlines() if any(n in l for n in names)]
made = 0
for i, x in enumerate(items):
    q, f, pg = x["q"], x.get("file",""), int(x.get("page",0) or 0)
    prod = x.get("product","") or ""
    neigh = []
    for j, y in enumerate(items):
        if j == i or y["q"] == q: continue
        if (prod and y.get("product","") == prod) or (prod and prod in y["text"]) or (x["text"] and x["text"][:6] in y["text"]):
            neigh.append({"ref": f"info#{j}", "q": y["q"], "type": y["type"], "text": y["text"], "quote": y.get("quote","") or ""})
    # one pack needs the whole quarter's short texts to spot cross-item duplicates
    same_quarter = [{"ref": f"info#{j}", "type": y["type"], "text": y["text"]}
                    for j, y in enumerate(items) if j != i and y["q"] == q]
    # profile lines relevant to this item's own names / speaker
    item_names = set(re.findall(r"《([^》]+)》", x["text"]))
    item_lines = [l.strip() for l in prof.splitlines()
                  if any(n in l for n in item_names) or any(w and w in l for w in re.split(r"[（(·\s]+", x.get("speaker","") or "") if len(w) >= 2)]
    qctx = quarter_ctx(q) if x["type"] == "分析" else []
    pack = {
        "ref": f"info#{i}", "slug": slug, "q": q, "type": x["type"],
        "product": prod, "text": x["text"], "speaker": x.get("speaker","") or "",
        "date": x.get("date","") or "", "file": f, "page": pg,
        "quote": x.get("quote","") or "",
        "page_context": ctx(f, pg, x.get("quote","") or ""),
        "quarter_source_pages": qctx,
        "basis": x.get("basis","") or "",
        "same_product_other_quarters": neigh[:10],
        "same_quarter_other_items": same_quarter,
        "profile_name_lines": item_lines[:16] + nametable[:8],
        "checks": {
            "C1_numbers": "text 里的每个数字和日期，能否在 quote 里找到（注意 万/亿 与 million/billion 换算）？",
            "C2_cause": "text 里有 带动/驱动/归因/主因/因为/所以/抵消 这类词时，quote 里有没有同一主语、同一方向的明确说法？",
            "C3_tense": "quote 是计划或将来（scheduled/will/expect/target/予定），text 有没有保留 计划/定于/将于/预计 这类词？",
            "C4_speaker": "speaker 是不是 quote 所在段落亲自回答的人（不是翻译）？名字在档案人名表里吗？",
            "C5_dup": "和同产品其他季度的条目比，是不是同一件事且数字没更新？",
            "C6_wording": "text 里的收入/Bookings/DAU/MAU/玩家数 等口径用词，和 quote 一致吗？",
            "C7_quality": "是不是在复述财务表里一眼能看到的数，或者写了榜单名次/第三方机构数字/空话？"
        }
    }
    (outdir / f"{slug}_{i:03d}.json").write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
    made += 1
print(f"{slug}: wrote {made} evidence packs to {outdir}")
