"""Quarterly unadjusted closes (quarter-end close + quarter average) from Eastmoney, cross-checked against Tencent quotes where available.
usage: python -I tools/fetch_prices2.py -> work/market/prices.json
Market data is the one non-official input the user accepted (stock price & market cap).
"""
import sys, json, time, pathlib, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "work/market/prices.json"
T = {  # slug: (eastmoney secid, tencent code or None, ticker, ccy)
    "tencent": ("116.00700", "hk00700", "0700.HK", "HKD"),
    "netease": ("116.09999", "hk09999", "9999.HK", "HKD"),
    "nintendo": ("176.7974", None, "7974.T", "JPY"),
    "krafton": ("177.259960", None, "259960.KS", "KRW"),
    "ubisoft": ("186.UBI", None, "UBI.PA", "EUR"),
    "37": ("0.002555", "sz002555", "002555.SZ", "CNY"),
    "sony": ("176.6758", None, "6758.T", "JPY"),
    "microsoft": ("105.MSFT", "usMSFT.OQ", "MSFT", "USD"),
    "ea": ("105.EA", "usEA.OQ", "EA", "USD"),
    "taketwo": ("105.TTWO", "usTTWO.OQ", "TTWO", "USD"),
    "roblox": ("106.RBLX", "usRBLX.N", "RBLX", "USD"),
}
UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://quote.eastmoney.com/"}

def get(url):
    for i in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                b = r.read().decode("utf-8")
            if b.strip(): return b
        except Exception as e:
            pass
        time.sleep(3 + 4 * i)
    return ""

def em(secid):
    u = f"https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={secid}&fields1=f1,f3&fields2=f51,f53&klt=101&fqt=0&beg=20221201&end=20261010"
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

data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
ONLY = sys.argv[1:]
for slug, (sid, tc, tk, ccy) in T.items():
    if ONLY and slug not in ONLY: continue
    px = em(sid); src = "东方财富日K（不复权收盘价）"
    chk = tx(tc) if tc else {}
    if not px and chk:
        px, chk, src = chk, {}, "腾讯行情日K（不复权收盘价）"
    if not px:
        print(slug, "FAILED"); continue
    mism = [(d, px[d], chk[d]) for d in px if d in chk and abs(px[d] - chk[d]) > 1e-6 * max(1, px[d])]
    res = {"ticker": tk, "currency": ccy, "source": src + ("，经腾讯行情逐日交叉核对" if chk else ""),
           "crosscheck_days": len([d for d in px if d in chk]), "crosscheck_mismatch": mism[:10]}
    for y in range(2023, 2027):
        for q in range(1, 5):
            ds = sorted(d for d in px if int(d[:4]) == y and (int(d[5:7]) - 1) // 3 + 1 == q)
            if not ds: continue
            res[f"{y}Q{q}"] = {"end": px[ds[-1]], "end_date": ds[-1], "avg": round(sum(px[d] for d in ds) / len(ds), 4), "days": len(ds)}
    data[slug] = res
    print(slug, tk, "quarters", len([k for k in res if k[:2] == "20"]), "xcheck days", res["crosscheck_days"], "mismatch", len(mism))
    time.sleep(2)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
