"""Cleanup helper: prune off-scope cash-flow-statement comparative values.

The contract metric cash_equivalents is a point-in-time balance-sheet item.
A cash flow statement's "期末現金及現金等價物" comparative column is the
prior-period END of the earlier half-year, not the prior balance-sheet date;
both are verbatim official numbers but must not be merged into one metric.
This removes ONLY those checked facts whose row label says 期末 and whose
period is "prior", leaving all other sealed facts untouched.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

for slug, q in [("xindong", "2024Q2"), ("xindong", "2025Q2")]:
    dd = Q.d_of(slug, q)
    n = 0
    for f in sorted((dd / "facts").glob("*_checked.json")):
        fs = Q.load(f).get("facts", [])
        keep = [x for x in fs if not (
            x.get("m") == "cash_equivalents" and x.get("period") == "prior"
            and "期末" in str(x.get("row", "")))]
        if len(keep) != len(fs):
            Q.save(f, {"facts": keep}); n += len(fs) - len(keep)
    fs, c = Q.all_facts(slug, q)
    print("PRUNE", slug, q, n, "merged", len(fs), "conflicts", len(c))
