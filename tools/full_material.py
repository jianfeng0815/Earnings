"""A deterministic, complete evidence ledger for one company-quarter.

Every PDF page and every transcript line of every local text file for the
quarter is accounted for. Blocks are consecutive, non-overlapping slices of
one physical page or one transcript file; a code like A3.2 means "file A,
page 3, second slice". Nothing is ranked, sampled, or dropped: a caller can
walk the whole list and prove it read everything.

Usage: python -I tools/full_material.py <slug> <quarter> [--write]
       python -I tools/full_material.py --list
"""
import sys, json, pathlib, hashlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEXT = ROOT / "work/text"
LEDGER = ROOT / "work/full_material"
CHUNK = 9000
PAGE = "=== PAGE "


def letter(n):
    """A..Z, then AA.., unique within one company-quarter."""
    s = ""
    while True:
        s = chr(ord("A") + n % 26) + s
        n = n // 26 - 1
        if n < 0:
            return s


def slices(text, code, stem, kind, page=None, line_base=0):
    """Split one physical unit into <=CHUNK-char consecutive slices."""
    out = []
    for i in range(0, len(text), CHUNK):
        part = text[i:i + CHUNK]
        if not part.strip():
            continue
        n = len(out) + 1
        cid = f"{code}.{n}" if len(text) > CHUNK else code
        out.append({"code": cid, "file": stem + ".txt", "kind": kind,
                    "text": part, "char_start": i,
                    "char_end": i + len(part),
                    **({"page": page} if page else {}),
                    **({"line_start": line_base + text[:i].count("\n"),
                        "line_end": line_base + text[:i + len(part)].count("\n")}
                       if kind == "lines" else {})})
    return out


def page_units(text):
    """Yield (physical page number, page text) for a textified PDF."""
    marks = list(re.finditer(r"=== PAGE (\d+) ===", text))
    if not marks:
        yield 1, text
        return
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        yield int(m.group(1)), text[m.end():end]


def quarter_files(slug, q):
    d = TEXT / slug
    return sorted(f for f in d.glob(f"{q}_*.txt") if f.stat().st_size > 0)


def transcript_page(lines, char_start):
    """Physical PDF-style page for a transcript character offset."""
    used, pg = 0, 1
    for l in lines:
        if l.startswith(PAGE):
            try:
                pg = int(l.split("===")[1].strip().split()[1])
            except Exception:
                pass
            continue
        used += len(l)
        if used > char_start:
            return pg
    return pg


def build(slug, q, write=True):
    fs = quarter_files(slug, q)
    out, codes, manifest = [], {}, []
    for fi, f in enumerate(fs):
        raw = f.read_text(encoding="utf-8", errors="replace")
        stem, code = f.stem, letter(fi)
        cat = stem.split("_")[1] if "_" in stem else "doc"
        is_transcript = "transcript" in cat
        manifest.append({"code": code, "file": f.name, "category": cat,
                         "chars": len(raw), "transcript": is_transcript})
        codes[code] = {"file": f.name, "kind": "lines" if is_transcript else "document"}
        if is_transcript:
            lines = raw.splitlines(keepends=True)
            numbered = [(i + 1, l) for i, l in enumerate(lines) if not l.startswith(PAGE)]
            merged = "".join(l for _, l in numbered)
            first = numbered[0][0] if numbered else 1
            bs = slices(merged, code, stem, "lines", line_base=first)
            for b in bs:
                b["page"] = transcript_page(lines, b["char_start"])
                codes[b["code"]] = {"file": f.name, "kind": "lines", "page": b["page"]}
        else:
            bs = []
            for pg, ptxt in page_units(raw):
                ps = slices(ptxt, f"{code}{pg}", stem, "page", page=pg)
                for b in ps:
                    codes[b["code"]] = {"file": f.name, "kind": "page", "page": pg}
                bs.extend(ps)
        out.extend(bs)
    out.sort(key=lambda b: (b["file"], b["char_start"]))
    d = {"slug": slug, "quarter": q, "files": manifest, "n_files": len(fs),
         "n_blocks": len(out), "n_chars": sum(len(b["text"]) for b in out),
         "source_chars": sum(m["chars"] for m in manifest),
         "codes": codes, "blocks": out}
    d["ledger_sha256"] = hashlib.sha256(
        json.dumps(d["blocks"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    if write:
        dest = LEDGER / slug / q
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "blocks.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def list_pairs():
    out = []
    for slug in sorted(x.name for x in TEXT.iterdir() if x.is_dir()):
        fs = sorted((TEXT / slug).glob("*.txt"))
        for q in sorted({f.name.split("_")[0] for f in fs}):
            out.append((slug, q))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        ps = list_pairs()
        print(json.dumps({"pairs": len(ps), "list": ps}, ensure_ascii=False))
    else:
        slug, q = sys.argv[1], sys.argv[2]
        d = build(slug, q)
        print(json.dumps({k: v for k, v in d.items() if k not in ("blocks", "codes")},
                         ensure_ascii=False))
