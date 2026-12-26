"""Extend the accepted market-data section to tier-2 companies.

Same sources and same daily cross-check as tools/fetch_prices2.py (Eastmoney
unadjusted closes, Tencent quotes where available). Only writes companies with
a verified quote series; no price is invented. Never touches the delivered 11
companies' entries.

usage: python -I tools/tier2_prices.py [slug ...]
"""
import sys, json, time, pathlib, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "work/market/prices.json"
# slug: (eastmoney secid, tencent code or None, ticker, currency)
T = {
    "xindong": ("116.02400", "hk02400", "02400.HK", "HKD"),
    "century": ("0.002602", "sz002602", "002602.SZ", "CNY"),
    "gbits": ("1.603444", "sh603444", "603444.SH", "CNY"),
    "perfect": ("0.002624", "sz002624", "002624.SZ", "CNY"),
    "bilibili": ("105.BILI", "usBILI.OQ", "BILI", "USD"),
    "bandai": ("176.7832", None, "7832.T", "JPY"),
    "square": ("176.9684", None, "9684.T", "JPY"),
    "segasammy": ("176.6460", None, "6460.T", "JPY"),
    "ncsoft": ("177.036570", None, "036570.KS", "KRW"),
    "netmarble": ("177.251270", None, "251270.KS", "KRW"),
    "sea": ("105.SE", "usSE.N", "SE", "USD"),
    "cdprojekt": ("190.CDR", None, "CDR.WA", "PLN"),
    "shiftup": ("177.462870", None, "462870.KS", "KRW"),
    "kakaogames": ("177.293490", None, "293490.KQ", "KRW"),
    "dena": ("176.2432", None, "2432.T", "JPY"),
    "kingsoft": ("116.03888", "hk03888", "03888.HK", "HKD"),
}
UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://quote.eastmoney.com/"}


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                b = r.read().decode("utf-8")
            if b.strip(): return b
        except Exception:
            pass
        time.sleep(2 + 3 * i)
    return ""


def em(secid):
    u = (f"https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={secid}"
         f"&fields1=f1,f3&fields2=f51,f53&klt=101&fqt=0&beg=20221201&end=20261010")
    b = get(u)
    k = (json.loads(b).get("data") or {}).get("klines") if b else None
    return {d: float(c) for d, c in (x.split(",") for x in (k or []))}


def tx(code):
    res = {}
    for a, z in (("2022-12-01", "2024-06-30"), ("2024-07-01", "2026-10-10")):
        b = get(f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},day,{a},{z},800,bfq")
        if not b: continue
        d = json.loads(b)["data"][code]
        for row in d.get("day") or d.get("bfqday") or []:
            res[row[0]] = float(row[2])
    return res


def main(slugs):
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    report = {}
    for slug in slugs:
        sid, tc, tk, ccy = T[slug]
        px = em(sid); src = "东方财富日K（不复权收盘价）"
        chk = tx(tc) if tc else {}
        if not px and chk: px, chk, src = chk, {}, "腾讯行情日K（不复权收盘价）"
        if not px:
            report[slug] = {"state": "no_series"}; print(slug, "FAILED"); continue
        mism = [(d, px[d], chk[d]) for d in px if d in chk and abs(px[d] - chk[d]) > 1e-6 * max(1, px[d])]
        if mism:
            report[slug] = {"state": "crosscheck_mismatch", "n": len(mism), "sample": mism[:5]}
            print(slug, "CROSSCHECK MISMATCH", len(mism)); continue
        res = {"ticker": tk, "currency": ccy, "source": src + ("，经腾讯行情逐日交叉核对" if chk else ""),
               "crosscheck_days": len([d for d in px if d in chk]), "crosscheck_mismatch": []}
        for y in range(2023, 2027):
            for q in range(1, 5):
                ds = sorted(d for d in px if int(d[:4]) == y and (int(d[5:7]) - 1) // 3 + 1 == q)
                if not ds: continue
                res[f"{y}Q{q}"] = {"end": px[ds[-1]], "end_date": ds[-1],
                                   "avg": round(sum(px[d] for d in ds) / len(ds), 4), "days": len(ds)}
        # Only publish a company with full 2023Q1-2026Q3 coverage; a partial
        # price series would produce a half-empty 市场数据 block.
        have = [q for q in (f"{y}Q{q}" for y in range(2023, 2027) for q in range(1, 5))
                if q in res and q <= "2026Q3"]
        if len(have) < 15:
            report[slug] = {"state": "partial_series", "quarters": have}
            print(slug, "PARTIAL", len(have)); continue
        data[slug] = res
        report[slug] = {"state": "ok", "quarters": len(have), "crosscheck_days": res["crosscheck_days"]}
        print(slug, tk, "quarters", len(have), "xcheck days", res["crosscheck_days"])
        time.sleep(1)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "work/hy4_batch/rollout_all/tier2_prices_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    main(sys.argv[1:] or list(T))
