"""Print one page. usage: python -I tools/page.py <slug> <file-substring> <page>"""
import sys, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug, sub, pg = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = [f for f in sorted((ROOT / "work" / "text" / slug).glob("*.txt")) if sub in f.name]
if len(fs) != 1: print("matches:", [f.name for f in fs]); sys.exit(1)
t = fs[0].read_text(encoding="utf-8")
if pg == 0: print(t[:20000]); sys.exit()
parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
d = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
print(f"[{fs[0].name} page {pg}/{max(d) if d else 0}]"); print(d.get(pg, "NO SUCH PAGE"))
