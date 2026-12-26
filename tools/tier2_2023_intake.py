"""Fetch the 2023Q1 base-year official documents for the tier-2 delivery.

Read-only cloud archive -> local raw_docs cache, then local textify.
Only files whose name starts with 2023Q1 are fetched; no other quarter is
touched, and existing local files are never overwritten.

usage: python -I tools/tier2_2023_intake.py list   [slug ...]
       python -I tools/tier2_2023_intake.py fetch  [slug ...]
       python -I tools/tier2_2023_intake.py textify [slug ...]
"""
import sys, json, pathlib, subprocess, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pipeline_config import Config

CFG = Config()
ROOT = pathlib.Path(__file__).resolve().parents[1]
TD = pathlib.Path("C:/Users/richardjfhe/AppData/Local/Programs/tdrive/tdrive.exe")
CLOUD_ROOT = {
    "earnings": "tdrive:/游戏行业财报资料库/Earnings财报原文",
    "presentation": "tdrive:/游戏行业财报资料库/Presentation业绩会",
    "transcript": "tdrive:/游戏行业财报资料库/Transcript业绩会现场逐字稿和QA",
}
LOCAL = pathlib.Path("D:/Antigravity-workspace/Earnings/cache/raw_docs")
Q = "2023Q1"
STATE = ROOT / "work/hy4_batch/rollout_all" / "tier2_2023_intake.json"
TIER2 = [s for s, c in CFG.companies.items() if c["tier"] == 2]


def cloud_files(cat, dirname):
    """Walk the paged cloud listing and return every 2023Q1 node."""
    path = f"{CLOUD_ROOT[cat]}/{dirname}"
    rows, page = [], 0
    while page < 12:
        cmd = [str(TD), "ls", path, "--json"] + (["--next"] if page else [])
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            return rows, f"ls failed: {(r.stderr or r.stdout)[-200:]}"
        try:
            d = json.loads(r.stdout)["data"]
        except Exception as e:
            return rows, f"ls parse: {e}: {r.stdout[:200]}"
        rows += [f for f in d.get("files", []) if f["name"].startswith(Q)]
        if not d.get("has_next"):
            return rows, None
        page += 1
    return rows, "listing exceeded 12 pages"


def listing(slugs):
    out = {}
    for s in slugs:
        c = CFG.companies[s]
        ent = {"local_dir": str(LOCAL / c["raw_dir"]), "categories": {}}
        for cat in ("earnings", "presentation", "transcript"):
            dn = c["cloud_dirs"].get(cat)
            if not dn:
                ent["categories"][cat] = {"dir": None, "files": [], "error": None}
                continue
            rows, err = cloud_files(cat, dn)
            ent["categories"][cat] = {"dir": dn, "source_ok": CFG.source_ok(s, cat),
                                      "files": [{"name": f["name"], "ext": f.get("ext", ""),
                                                 "size": f.get("size"), "file_id": f.get("file_id"),
                                                 "tdrive_path": f.get("tdrive_path")} for f in rows],
                                      "error": err}
        out[s] = ent
    STATE.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def local_name(f):
    ext = f.get("ext") or ""
    n = f["name"]
    return n if n.lower().endswith("." + ext.lower()) or not ext else n + "." + ext


def fetch(slugs):
    d = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else listing(slugs)
    log = {"downloaded": [], "skipped": [], "failed": [], "locator_only": []}
    for s in slugs:
        dest = LOCAL / CFG.companies[s]["raw_dir"]
        dest.mkdir(parents=True, exist_ok=True)
        for cat, ent in d[s]["categories"].items():
            for f in ent["files"]:
                name = local_name(f)
                if (dest / name).exists():
                    log["skipped"].append(f"{s}/{cat}/{name}")
                    continue
                # Third-party transcript is a locating hint only; keep it in the
                # cache for intake completeness but never as fact evidence.
                if cat == "transcript" and not ent.get("source_ok"):
                    log["locator_only"].append(f"{s}/{cat}/{name}")
                path = f["tdrive_path"] or f"{CLOUD_ROOT[cat]}/{ent['dir']}/{f['name']}"
                r = subprocess.run([str(TD), "cp", path, str(dest), "--json"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                ok = False
                try:
                    ok = json.loads(r.stdout).get("code") == 0 and r.returncode == 0
                except Exception:
                    pass
                if ok and (dest / name).exists():
                    log["downloaded"].append(f"{s}/{cat}/{name}")
                else:
                    log["failed"].append({"file": f"{s}/{cat}/{name}",
                                         "reason": (r.stderr or r.stdout)[-300:]})
    (ROOT / "work/hy4_batch/rollout_all/tier2_2023_fetch.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    return log


def textify(slugs):
    out = []
    for s in slugs:
        dest = ROOT / "work/text" / s
        dest.mkdir(parents=True, exist_ok=True)
        raw = LOCAL / CFG.companies[s]["raw_dir"]
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "tools/textify.py"),
                            str(raw), str(dest), "^" + Q],
                           cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        files = sorted(p.name for p in dest.glob(Q + "*"))
        out.append({"slug": s, "returncode": r.returncode, "texts": len(files),
                    "tail": (r.stdout + r.stderr)[-200:]})
    (ROOT / "work/hy4_batch/rollout_all/tier2_2023_textify.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, slugs = sys.argv[1], sys.argv[2:] or TIER2
    r = {"list": listing, "fetch": fetch, "textify": textify}[cmd](slugs)
    if cmd == "list":
        for s, ent in r.items():
            print(s, {c: (len(x["files"]), x["error"]) for c, x in ent["categories"].items()})
    elif cmd == "fetch":
        print("downloaded", len(r["downloaded"]), "skipped", len(r["skipped"]),
              "failed", len(r["failed"]), "locator_only", len(r["locator_only"]))
        for x in r["failed"]: print("FAILED", x)
    else:
        for x in r: print(x)
