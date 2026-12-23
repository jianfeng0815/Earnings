"""Search page-marked text. usage: python -I tools/find.py <slug> <regex> [filename-substring] [context_chars]
Prints file | page | snippet. Case-insensitive."""
import sys, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
sub = sys.argv[3] if len(sys.argv) > 3 else ""
ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 120
n = 0
for f in sorted((ROOT / "work" / "text" / slug).glob("*.txt")):
    if sub and sub not in f.name: continue
    t = f.read_text(encoding="utf-8")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    segs = [(0, parts[0])] + [(int(parts[i]), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    for pg, body in segs:
        for m in pat.finditer(body):
            a, b = max(0, m.start() - ctx), m.end() + ctx
            print(f"{f.name} | p{pg} | {body[a:b].replace(chr(10), ' ')}")
            n += 1
            if n > 400: print("...truncated"); sys.exit()
