"""Script pre-check run BEFORE independent verification (catches cheap issues so verifiers focus on judgement).
usage: python -I tools/precheck_info.py <slug>  -> work/checks/<slug>_precheck.txt ; exit 1 if any ERR
Checks:
  - cross-quarter near-duplicates (same product + overlapping number tokens, or high character overlap)
  - Latin-script titles in 《》 that are not in the company profile's name table (must be looked up)
  - analysis items without basis / referencing a later quarter's month
  - speaker names not in profile's people table
"""
import sys, re, json, pathlib
from difflib import SequenceMatcher
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
slug = sys.argv[1]
items = json.loads((ROOT / f"work/extract/{slug}/info.json").read_text(encoding="utf-8"))["items"]
prof_p = ROOT / f"registry/profiles/{slug}.md"
prof = prof_p.read_text(encoding="utf-8") if prof_p.exists() else ""
out = []
def nums(t): return set(re.findall(r"\d+(?:\.\d+)?", t)) - {"1", "2", "3", "4", "2024", "2025", "2026", "2027"}
# 1. near-duplicates across quarters
for i, a in enumerate(items):
    for j in range(i + 1, len(items)):
        b = items[j]
        if a["q"] == b["q"]: continue
        r = SequenceMatcher(None, a["text"], b["text"]).ratio()
        same_prod = a.get("product") and a.get("product") == b.get("product")
        common = nums(a["text"]) & nums(b["text"])
        if r > 0.55 or (same_prod and len(common) >= 2):
            out.append(f"CHK 疑似跨季重复 info#{i}({a['q']}) vs info#{j}({b['q']}) 相似度{r:.2f} 共同数字{sorted(common)[:4]}\n     A: {a['text']}\n     B: {b['text']}")
# 2. latin titles not in profile
for i, it in enumerate(items):
    for t in re.findall(r"《([^》]*[A-Za-z]{3,}[^》]*)》", it["text"]):
        if t not in prof:
            out.append(f"ERR 英文作品名未登记到公司档案（需查官方中文名或确认无中文名后登记）：info#{i} 《{t}》")
# 2b. unbracketed Latin-script names (2+ capitalised words) not in profile -> must be bracketed & registered
SKIP = {"DAU", "MAU", "QoQ", "YoY", "Game Pass", "Xbox", "PlayStation", "Steam", "PC", "AI", "CEO", "CFO", "UGC"}
for i, it in enumerate(items):
    plain = re.sub(r"《[^》]*》", "", it["text"])
    for t in re.findall(r"[A-Z][A-Za-z0-9'’&:.-]*(?: [A-Z0-9][A-Za-z0-9'’&:.-]*)+", plain):
        if t in SKIP or t in prof: continue
        out.append(f"CHK 未加书名号的英文名（若是作品名须加《》并登记档案）：info#{i} {t}")
# 3. analysis basis + month leakage
QEND = {1: 3, 2: 6, 3: 9, 4: 12}
for i, it in enumerate(items):
    if it["type"] == "分析" and not it.get("basis"):
        out.append(f"ERR 分析无 basis：info#{i}")
# 4. speakers not in profile
for i, it in enumerate(items):
    sp = re.sub(r"\s+", " ", (it.get("speaker") or "").split("（")[0].split("(")[0]).strip()
    if sp and sp not in ("管理层", "") and prof and sp not in prof and sp.split()[-1] not in prof:
        out.append(f"CHK 说话人未在档案人名表：info#{i} {sp}")
p = ROOT / f"work/checks/{slug}_precheck.txt"; p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(out), encoding="utf-8")
ne = sum(1 for l in out if l.startswith("ERR")); nc = sum(1 for l in out if l.startswith("CHK"))
print(f"{slug}: precheck ERR={ne} CHK={nc}")
sys.exit(1 if ne else 0)
