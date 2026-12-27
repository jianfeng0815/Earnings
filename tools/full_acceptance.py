"""Acceptance test for the full-corpus 本季要点.

Checks every finished quarter against the published content rules, and looks
for the facts the user named as must-have / must-not-have examples. The five
good examples are checked against the official原文 too, so a claim that cannot
be found in the local corpus is reported as a material gap, never invented.

Usage: python -I tools/full_acceptance.py
"""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import full_highlights as H
import full_highlights_run as R
import full_export as E
import content_gate as G

GOOD = {
    "B站《闪耀吧！噜咪》9/17全球上线、海外流水约45%": {
        "slug": "bilibili", "q": "2026Q3", "need": [["噜咪", "Lumi Master"], ["45%"]],
    },
    "B站《三国志：王道天下》12/24上线": {
        "slug": "bilibili", "q": "2026Q3", "need": [["王道天下", "San Wang"], ["12月24", "12/24", "December 24"]],
    },
    "B站2027产品线三款游戏与早期测试": {
        "slug": "bilibili", "q": "2026Q3",
        "need": [["仙境传说3", "Ragnarok Online 3", "激战", "MISTBOUND", "火凤燎原", "Ravages of Time"],
                 ["测试", "testing"]],
    },
    "B站中文业绩会问答（光荣特库摩授权/版号/三王与RO3）": {
        "slug": "bilibili", "q": "2026Q3",
        "need": [["光荣特库摩", "Koei Tecmo", "时空劫掠"], ["版号"]],
    },
    "Garena Free Fire带动bookings、AoV十周年动能": {
        "slug": "sea", "q": "2026Q3", "need": [["Free Fire"], ["AoV", "Arena of Valor", "十周年", "10th"]],
    },
}

BAD = [
    "NCSOFT 多平台可玩",
    "世嘉 假日销售措施",
]


def corpus_contains(slug, q, terms):
    """Any term group present in the local official原文 of that quarter."""
    d = H.ledger(slug, q)
    text = "\n".join(b["text"] for b in d["blocks"]).casefold()
    return [any(t.casefold() in text for t in group) for group in terms]


def item_hit(items, groups):
    """A single item or one product's set of items must contain every group."""
    blob = "\n".join(str(x.get("text", "")) for x in items).casefold()
    return [any(t.casefold() in blob for t in group) for group in groups]


def main():
    pairs = R.pairs()
    done = [(s, q) for s, q in pairs if (H.OUT / s / q / "final_items.json").exists()]
    print("final item files", len(done), "of", len(pairs))
    stat = collections.Counter()
    examples = []
    selected_by_quarter = {}
    for s, q in done:
        items = E.key_candidates(s, q) + json.loads((H.OUT / s / q / "final_items.json").read_text(encoding="utf-8"))
        selected, st = E.select(s, q, items)
        selected_by_quarter[(s, q)] = selected
        for k, v in st.items():
            stat[k] += v
        for it in items:
            t = str(it.get("text", ""))
            if len(t) > 80:
                stat["long_text"] += 1
            if G.game_focus_issues(t, str(it.get("type", ""))):
                stat["content_rule"] += 1
                examples.append((s, q, t[:90], G.game_focus_issues(t, str(it.get("type", "")))[0]))
        stat["quarters_with_selected"] += bool(selected)
    print("selection/content", json.dumps(dict(stat), ensure_ascii=False))
    for x in examples[:15]:
        print("CONTENT", x)
    print("\nGOOD EXAMPLES")
    for name, cfg in GOOD.items():
        s, q = cfg["slug"], cfg["q"]
        p = H.OUT / s / q / "final_items.json"
        # The workbook shows only items that pass the published Excel rules,
        # so that is the set the acceptance test must judge.
        items = selected_by_quarter.get((s, q), [])
        hit = item_hit(items, cfg["need"])
        src = corpus_contains(s, q, cfg["need"])
        status = ("PASS" if all(hit) else
                  "MATERIAL GAP (not in local official原文)" if not all(src) else "FAIL")
        print(status, "|", name, "| in items", hit, "| in原文", src)
    print("\nBAD EXAMPLES")
    blob = []
    for s, q in done:
        blob += [str(x.get("text", "")) for x in
                 json.loads((H.OUT / s / q / "final_items.json").read_text(encoding="utf-8"))]
    for name in BAD:
        keys = {"NCSOFT 多平台可玩": ["准备中的新作按PC、移动、主机多平台可玩开发"],
                "世嘉 假日销售措施": ["Consumer以各作品宣传及假日销售措施"]}[name]
        found = [x for x in blob if any(k in x for k in keys)]
        print(("FAIL" if found else "PASS"), "|", name, "|", len(found), found[:3])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
