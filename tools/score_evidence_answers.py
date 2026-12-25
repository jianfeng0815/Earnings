"""Check HY4 binary answers against the evidence packs and the Opus answer key.

usage: python -I tools/score_evidence_answers.py
"""
import sys, json, pathlib, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
V = ROOT / "work" / "eval_hy" / "verify3"
PACKS, ANS = V / "packs", V / "answers"
CK = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
SLUGS = {"netease": 86, "roblox": 88, "tencent": 79}


def norm(s):
    return re.sub(r"\s+", "", s or "")


def pack_corpus(p):
    """Every string in the pack that counts as quotable evidence."""
    bits = []
    for k in ["text", "quote", "page_context", "basis", "speaker", "product", "file"]:
        bits.append(str(p.get(k, "") or ""))
    for x in p.get("same_product_other_quarters", []):
        bits += [x.get("text", ""), x.get("quote", "")]
    for x in p.get("same_quarter_other_items", []):
        bits.append(x.get("text", ""))
    for x in p.get("profile_name_lines", []):
        bits.append(str(x))
    for fn, pg, body in p.get("quarter_source_pages", []):
        bits += [fn, body]
    return norm(" ".join(bits))


def load_key(slug, n):
    """Known Opus first-round issues, limited to indices present in the test set."""
    d = json.loads((ROOT / "work" / "checks" / f"{slug}_verify_info.json").read_text(encoding="utf-8"))
    out = collections.defaultdict(list)
    for x in d["issues"]:
        refs = [int(m) for m in re.findall(r"info#(\d+)", x["ref"])]
        for r in refs:
            if r < n:
                out[r].append({"kind": x["kind"], "detail": x["detail"]})
    return out


def main():
    report = {"per_slug": {}, "total": {}}
    for slug, n in SLUGS.items():
        packs = {}
        for f in sorted(PACKS.glob(f"{slug}_*.json")):
            p = json.loads(f.read_text(encoding="utf-8"))
            packs[p["ref"]] = p
        bad = []
        lines = []
        f = ANS / f"{slug}.jsonl"
        if f.is_file():
            for ln, raw in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    lines.append(json.loads(raw))
                except Exception as e:
                    bad.append(f"line {ln}: bad json ({e})")
        byref = {}
        for a in lines:
            r = str(a.get("ref", ""))
            if r in byref:
                bad.append(f"duplicate ref {r}")
            byref[r] = a
        # format + self-consistency checks
        valids = {}
        for r, a in byref.items():
            errs = []
            if r not in packs:
                errs.append("ref not in packs")
            for c in CK:
                if a.get(c) not in ("fail", "pass", "na"):
                    errs.append(f"{c}={a.get(c)!r} invalid")
            ev = a.get("evidence", {})
            if not isinstance(ev, dict):
                errs.append("evidence not object")
                ev = {}
            corpus = pack_corpus(packs[r]) if r in packs else ""
            for c in CK:
                if a.get(c) == "fail":
                    q = str(ev.get(c, "") or "")
                    if len(norm(q)) < 4:
                        errs.append(f"{c} fail with no quoted evidence")
                    elif norm(q)[:60] not in corpus:
                        errs.append(f"{c} evidence not verbatim in pack: {q[:60]!r}")
            for c in ev:
                if c not in CK:
                    errs.append(f"evidence key {c} unknown")
            if not errs:
                valids[r] = a
            else:
                bad.extend(f"{r}: {e}" for e in errs)
        # score against known issues
        key = load_key(slug, n)
        flags = {int(r.split("#")[1]) for r, a in valids.items() if any(a.get(c) == "fail" for c in CK)}
        scriptd = json.loads((V / f"script_{slug}.json").read_text(encoding="utf-8"))
        script_flags = {int(m.group(1)) for l in scriptd["lines"]
                        for m in [re.search(r"info\.json#(\d+)", l)] if m}
        union = flags | script_flags
        hits = sorted(set(key) & flags)
        missed = sorted(set(key) - flags)
        extra = sorted(flags - set(key))
        union_hits = sorted(set(key) & union)
        union_extra = sorted(union - set(key))
        bykind = collections.Counter()
        hitkind = collections.Counter()
        for r in key:
            for k in key[r]:
                bykind[k["kind"]] += 1
                if r in flags:
                    hitkind[k["kind"]] += 1
        bycheck = collections.Counter(c for a in valids.values() for c in CK if a.get(c) == "fail")
        report["per_slug"][slug] = {
            "packs": len(packs), "answer_lines": len(lines), "valid_lines": len(valids),
            "format_errors": bad, "known_issues": len(key), "caught": len(hits),
            "missed": missed, "hit_rate": round(len(hits) / max(1, len(key)), 3),
            "extra_flags": len(extra), "extra_refs": extra,
            "script_only_refs": sorted(script_flags - flags),
            "union_caught": len(union_hits),
            "union_hit_rate": round(len(union_hits) / max(1, len(key)), 3),
            "union_missed": sorted(set(key) - union),
            "union_extra_flags": len(union_extra),
            "hit_by_kind": dict(hitkind), "key_by_kind": dict(bykind),
            "fails_by_check": dict(bycheck),
            "hits": hits,
        }
    ks = ["packs", "answer_lines", "valid_lines", "known_issues", "caught", "extra_flags",
          "union_caught", "union_extra_flags"]
    report["total"] = {k: sum(v[k] for v in report["per_slug"].values()) for k in ks}
    report["total"]["hit_rate"] = round(report["total"]["caught"] / max(1, report["total"]["known_issues"]), 3)
    report["total"]["union_hit_rate"] = round(report["total"]["union_caught"] / max(1, report["total"]["known_issues"]), 3)
    report["total"]["format_errors"] = sum(len(v["format_errors"]) for v in report["per_slug"].values())
    out = V / "score.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for slug, v in report["per_slug"].items():
        print(f"{slug}: {v['answer_lines']}/{v['packs']} answers, {v['valid_lines']} valid, "
              f"caught {v['caught']}/{v['known_issues']} known issues ({v['hit_rate']:.0%}), "
              f"{v['extra_flags']} extra flags, {len(v['format_errors'])} format errors")
        print("   by kind:", {k: f"{v['hit_by_kind'].get(k,0)}/{n}" for k, n in v["key_by_kind"].items()})
        print("   fails by check:", v["fails_by_check"])
        print(f"   + script checks: {v['union_caught']}/{v['known_issues']} ({v['union_hit_rate']:.0%}), "
              f"still missed {len(v['union_missed'])}, extra flags {v['union_extra_flags']}")
        print("   missed by HY4:", v["missed"])
    print("TOTAL:", report["total"])
    print("wrote", out)


if __name__ == "__main__":
    main()
