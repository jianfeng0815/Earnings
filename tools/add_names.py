"""Append verified name rows to a company profile's section 3 table.
usage: python -I tools/add_names.py <slug> '<原名>|<采用名>|<来源>' ['...']
Skips names already present.
"""
import sys, re, pathlib
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
p = ROOT / f"registry/profiles/{slug}.md"
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("## 3"))
end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
last_row = max(i for i in range(start, end) if lines[i].startswith("|"))
added = []
for arg in sys.argv[2:]:
    orig, name, src = [x.strip() for x in arg.split("|", 2)]
    if re.search(rf"^\|\s*{re.escape(orig)}\s*\|", "\n".join(lines[start:end]), re.M):
        continue
    last_row += 1
    lines.insert(last_row, f"| {orig} | {name} | {src} |")
    end += 1
    added.append(orig)
p.write_text("\n".join(lines), encoding="utf-8")
print(slug, "added:", added)
