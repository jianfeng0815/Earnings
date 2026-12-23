"""Convert raw source docs to UTF-8 text with page / line markers.
usage: python -I textify.py <raw_company_dir> <out_dir> [quarter_prefix_regex]
PDF  -> '=== PAGE n ===' markers (n = physical page, 1-based)
HTML -> tables rendered as ' | ' rows; '=== PAGE n ===' every 150 lines (pseudo-page, cite as 'blk n')
MD/TXT copied; XLS/XLSX -> one block per sheet.
"""
import sys, re, pathlib, warnings
sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore")
import fitz
raw, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else r"^202[4-6]Q")
out.mkdir(parents=True, exist_ok=True)

def html_text(p):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(p.read_bytes(), "lxml")
    for t in soup(["script", "style"]): t.decompose()
    for tr in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        cells = [c for c in cells if c and c not in ("$", "%", ")")]
        tr.replace_with(soup.new_string("\n" + " | ".join(cells) + "\n"))
    txt = soup.get_text("\n")
    lines = [re.sub(r"[ \t\xa0]+", " ", l).strip() for l in txt.splitlines()]
    lines = [l for l in lines if l]
    outl = []
    for i, l in enumerate(lines):
        if i % 150 == 0: outl.append(f"=== PAGE {i//150+1} ===")
        outl.append(l)
    return "\n".join(outl)

for p in sorted(raw.rglob("*")):
    if not p.is_file() or not pat.search(p.name): continue
    ext = p.suffix.lower(); dst = out / (p.stem + ".txt")
    try:
        if ext == ".pdf":
            doc = fitz.open(p)
            txt = "\n".join(f"=== PAGE {i+1} ===\n{pg.get_text()}" for i, pg in enumerate(doc))
        elif ext in (".html", ".htm"):
            txt = html_text(p)
        elif ext in (".md", ".txt"):
            txt = p.read_text(encoding="utf-8", errors="replace")
        elif ext in (".xls", ".xlsx"):
            import pandas as pd
            xs = pd.read_excel(p, sheet_name=None, header=None)
            txt = "\n".join(f"=== PAGE {i+1} === sheet:{n}\n" + df.fillna("").astype(str).to_csv(sep="|", index=False, header=False) for i, (n, df) in enumerate(xs.items()))
        else:
            continue
        dst.write_text(txt, encoding="utf-8")
        print(f"{len(txt):>9} {dst.name}")
    except Exception as e:
        print("FAIL", p.name, e)
