"""Refresh the agent-office supervision dashboard from live workspace files.

Usage (from project root):
    python -I tools/office_status.py

Reads the roster, pinned evidence plans, sealed HY4 answers, verification
gates, converted parts, and batch logs. Writes work/checks/office_status.json,
which office/index.html loads. Read-only on all pipeline data.
"""
from __future__ import annotations

import collections
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "checks" / "office_status.json"
COPY = ROOT / "work" / "office" / "office_status.json"
ROLL = ROOT / "work" / "hy4_batch" / "rollout_all"
BATCH = ROOT / "work" / "hy4_batch"
EXTRACT = ROOT / "work" / "extract"
PLANS = ROOT / "registry" / "evidence_plans"
QUARTERS = [f"{y}Q{q}" for y in (2023, 2024, 2025, 2026) for q in range(1, 5)]
STAGE_NAMES = {
    0: "还没开始",
    1: "找好材料",
    2: "正在抄数",
    3: "正在核对",
    4: "核对通过",
    5: "整理完成",
}
LOG_NAMES = [
    "tier2_extract_q1q2_26.log",
    "tier2_extract_q3q4.log",
    "tier2_2026Q3_extract.log",
    "extract_run.log",
]
FULL = ROOT / "work" / "full_material"
STEP_NAME = {"read": "通读原文", "write": "挑要点成稿", "check": "独立复核"}


def load_json(path: Path, default=None):
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


DELIVERED_TIER1 = [
    "tencent", "netease", "sony", "nintendo", "microsoft", "ea",
    "taketwo", "roblox", "krafton", "ubisoft", "37",
]


def roster():
    """All company slugs; delivered tier-1 companies are excluded from the board."""
    text = (ROOT / "registry" / "companies.yaml").read_text(encoding="utf-8")
    slugs = re.findall(r"^\s*-\s*\{slug:\s*([a-z0-9_]+)", text, re.M)
    return [s for s in slugs if s not in DELIVERED_TIER1]


def plan_coverage():
    """slug -> quarter -> bool for both facts and info pinned plans."""
    out = collections.defaultdict(dict)
    for path in PLANS.glob("*.yaml"):
        text = path.read_text(encoding="utf-8", errors="replace")
        slug = path.stem
        for q in QUARTERS:
            block = re.search(rf"^  {q}:\n(.*?)(?=^  \d{{4}}Q\d:\n|\Z)", text, re.M | re.S)
            if not block:
                continue
            body = block.group(1)
            has_facts = re.search(r"^    facts:\n", body, re.M) is not None
            has_info = re.search(r"^    info:\n", body, re.M) is not None
            if has_facts or has_info:
                out[slug][q] = has_facts and has_info
    return out


def dirmax(path: Path):
    if not path.is_dir():
        return 0.0
    stamps = [p.stat().st_mtime for p in path.iterdir() if p.is_file()]
    return max(stamps) if stamps else 0.0



def full_material_status(now):
    """The current live pipeline: 46 companies x quarters of official material.

    Each pair has a blocks.json ledger, then read/write/check passes whose output
    files carry real mtimes. Recent mtimes are the actual "who is working now"
    signal -- process lists are not needed and would be misleading.
    """
    pairs = []
    for slug_dir in sorted(FULL.iterdir()):
        if not slug_dir.is_dir():
            continue
        for qdir in sorted(slug_dir.iterdir()):
            ledger = qdir / "blocks.json"
            if not qdir.is_dir() or not ledger.is_file():
                continue
            slug, q = slug_dir.name, qdir.name
            try:
                d = load_json(ledger, {})
                n_blocks = len(d.get("blocks") or [])
            except (OSError, ValueError):
                n_blocks = 0
            steps = {}
            for step in ("read", "write", "check"):
                folder = qdir / step
                if step == "write":
                    files = [p for p in (qdir / "write.json", qdir / "items_checked.json") if p.is_file()]
                else:
                    files = [p for p in folder.glob("[0-9][0-9][0-9][0-9].json")] if folder.is_dir() else []
                files = [p for p in files if not p.name.endswith(".usage.json")]
                done = len(files)
                age = round((now - max(p.stat().st_mtime for p in files)) / 60, 1) if files else None
                steps[step] = {"done": done, "age_min": age}
            # same packing rule as tools/full_highlights.py batches()
            cur, total_batches = 0, 0
            for b in d.get("blocks") or []:
                cost = len(b.get("text", "")) + 120
                if cur and cur + cost > 36000:
                    total_batches += 1; cur = 0
                cur += cost
            if cur: total_batches += 1
            steps["read"]["total"] = total_batches
            steps["check"]["total"] = total_batches
            steps["write"]["total"] = 1
            age = min((v["age_min"] for v in steps.values() if v["age_min"] is not None), default=None)
            pairs.append({
                "slug": slug, "quarter": q, "company_quarter": f"{slug} · {q}",
                "n_blocks": n_blocks, "steps": steps, "age_min": age,
            })
    steps = collections.Counter()
    work = []
    for r in pairs:
        for step in ("read", "write", "check"):
            s = r["steps"][step]
            steps[step] += s["done"]
            if s["age_min"] is not None and s["age_min"] <= 10 and step == "read":
                work.append({
                    "slug": r["slug"], "quarter": r["quarter"],
                    "company_quarter": r["company_quarter"], "step": step,
                    "step_name": STEP_NAME[step], "age_min": s["age_min"],
                    "done": s["done"], "total": s["total"],
                })
    work.sort(key=lambda x: x["age_min"])
    age = min((w["age_min"] for w in work), default=None)
    total_read = sum(r["steps"]["read"]["total"] for r in pairs)
    return {
        "pairs": len(pairs), "companies": len({r["slug"] for r in pairs}),
        "blocks": sum(r["n_blocks"] for r in pairs),
        "batches": total_read,
        "steps": dict(steps),
        "work": work,
        "idle_min": age,
        "recent": sorted([r for r in pairs if r["age_min"] is not None],
                         key=lambda r: r["age_min"])[:24],
    }

def build():
    now = time.time()
    slugs = roster()
    plans = plan_coverage()
    quality = load_json(ROLL / "quality_gaps.json", {"rows_detail": []})["rows_detail"]
    quality_idx = {(r["slug"], r["quarter"]): r for r in quality}
    tier2_status = load_json(ROLL / "tier2_rollout_status.json", {"rows": []})
    tier2_idx = {(r["slug"], r["quarter"]): r for r in tier2_status["rows"]}
    tier2_companies = {r["slug"] for r in tier2_status["rows"]}

    rows = []
    for slug in slugs:
        for q in QUARTERS:
            d = BATCH / slug / q
            snap = quality_idx.get((slug, q))
            t2 = tier2_idx.get((slug, q))
            if snap is None and t2 is None and not d.is_dir():
                continue
            both_plans = plans.get(slug, {}).get(q, False)
            if both_plans is False and snap:
                both_plans = bool(snap.get("facts_plan") and snap.get("info_plan"))
            facts = (d / f"{slug}_{q}_facts.json").is_file()
            info = (d / f"{slug}_{q}_info.json").is_file()
            verification = load_json(d / "verification.json", {})
            has_ver = (d / "verification.json").is_file()
            ver_pass = bool(verification.get("pass")) if has_ver else False
            parts_f = (EXTRACT / slug / "parts" / f"facts_{q}.json").is_file()
            parts_i = (EXTRACT / slug / "parts" / f"info_{q}.json").is_file()

            stage = 0
            if both_plans:
                stage = 1
            if facts or info:
                stage = 2
            if has_ver:
                stage = 3
            if ver_pass:
                stage = 4
            if parts_f and parts_i:
                stage = 5

            blockers = []
            if stage < 1:
                blockers.append("还没找好材料")
            if stage == 2 and not (facts and info):
                blockers.append("数字或要点缺一份")
            if has_ver and not ver_pass:
                blockers.append("没核对通过")
            if ver_pass and not (parts_f and parts_i):
                blockers.append("还没整理好")

            usage = {}
            for task in ("facts", "info"):
                u = load_json(d / f"{slug}_{q}_{task}_usage.json", {})
                if u:
                    usage[task] = {
                        "in": u.get("input_tokens"),
                        "out": u.get("output_tokens"),
                        "model": u.get("model"),
                    }
            mtime = dirmax(d)
            rows.append({
                "slug": slug,
                "quarter": q,
                "company_quarter": f"{slug} · {q}",
                "tier2": slug in tier2_companies,
                "stage": stage,
                "both_plans": both_plans,
                "files": {"facts": facts, "info": info, "verify": has_ver,
                          "parts_facts": parts_f, "parts_info": parts_i},
                "ver_pass": ver_pass,
                "ver_errors": len(verification.get("errors") or []),
                "usage": usage,
                "blockers": blockers,
                "mtime": mtime,
                "age_min": round((now - mtime) / 60) if mtime else None,
            })

    stages = collections.Counter(r["stage"] for r in rows)
    blockers = collections.Counter(b for r in rows for b in r["blockers"])
    by_quarter = collections.defaultdict(collections.Counter)
    for r in rows:
        by_quarter[r["quarter"]][r["stage"]] += 1
    recent = [r for r in rows if r["age_min"] is not None and r["age_min"] <= 15]
    active = [r for r in rows if r["age_min"] is not None and r["age_min"] <= 5 and r["stage"] < 5]
    companies = collections.defaultdict(collections.Counter)
    for r in rows:
        companies[r["slug"]][r["stage"]] += 1

    logs = {}
    for name in LOG_NAMES:
        p = ROLL / name
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        marks = re.findall(r"\[(\d+)/(\d+)\]", txt)
        logs[name] = {
            "done": int(marks[-1][0]) if marks else 0,
            "total": int(marks[-1][1]) if marks else 0,
            "idle_min": round((now - p.stat().st_mtime) / 60, 1),
        }

    # Recent work is assigned to desks by stage, so the office can show who is
    # busy and what each desk last touched. Rows ordered by most recent file mtime.
    recent_work = [
        {
            "company_quarter": r["company_quarter"],
            "slug": r["slug"],
            "quarter": r["quarter"],
            "stage": r["stage"],
            "age_min": r["age_min"],
            "blockers": r["blockers"],
        }
        for r in sorted(rows, key=lambda x: (x["age_min"] if x["age_min"] is not None
                                             else 10 ** 9, x["company_quarter"]))[:24]
    ]

    fm = full_material_status(now)

    return {
        "generated_at": time.strftime("%Y-%m-%d %H:%M"),
        "total": len(rows),
        "companies": len({r["slug"] for r in rows}),
        "quarters": sorted(by_quarter),
        "stage_names": STAGE_NAMES,
        "stages": dict(sorted(stages.items())),
        "blockers": dict(blockers),
        "by_quarter": {q: dict(sorted(by_quarter[q].items())) for q in sorted(by_quarter)},
        "recent_15min": {
            "rows": len(recent),
            "companies": sorted({r["slug"] for r in recent}),
            "quarters": dict(collections.Counter(r["quarter"] for r in recent)),
        },
        "active": [r["company_quarter"] for r in sorted(active, key=lambda x: x["age_min"] or 0)],
        "recent_work": recent_work,
        "idle_min": min((v["idle_min"] for v in logs.values()), default=None),
        "full_material": fm,
        "logs": logs,
        "company_stages": {k: dict(sorted(v.items())) for k, v in sorted(companies.items())},
        "delivered_tier1": DELIVERED_TIER1,
        "delivered_tier1_count": len(DELIVERED_TIER1),
        "rows": rows,
    }


def main():
    data = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    if COPY.parent.is_dir():
        with COPY.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"{OUT.relative_to(ROOT)}: {data['total']} company-quarters, "
          f"{data['stages'].get(5, 0)} in parts, "
          f"{len(data['active'])} active jobs")


if __name__ == "__main__":
    main()
