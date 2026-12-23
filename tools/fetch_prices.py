"""Fetch quarter-end close and quarter-average close for pilot tickers.
Source: Yahoo Finance via yfinance (the user accepted this non-official source for market data).
usage: python -I tools/fetch_prices.py  -> writes work/market/prices.json
"""
import sys, json, time, pathlib
sys.stdout.reconfigure(encoding="utf-8")
import yfinance as yf
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "work" / "market" / "prices.json"
OUT.parent.mkdir(parents=True, exist_ok=True)
TICKERS = {"tencent": "0700.HK", "netease": "9999.HK", "nintendo": "7974.T", "krafton": "259960.KS",
           "ubisoft": "UBI.PA", "37": "002555.SZ"}
CCY = {"0700.HK": "HKD", "9999.HK": "HKD", "7974.T": "JPY", "259960.KS": "KRW", "UBI.PA": "EUR", "002555.SZ": "CNY"}
data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for slug, tk in TICKERS.items():
    if slug in data and data[slug].get("2026Q3"):
        continue
    for attempt in range(6):
        try:
            h = yf.Ticker(tk).history(start="2022-12-01", end="2026-10-05", auto_adjust=False)
            if h.empty: raise RuntimeError("empty")
            break
        except Exception as e:
            print(tk, "retry", attempt, e); time.sleep(30 * (attempt + 1))
    else:
        print(tk, "FAILED"); continue
    h.index = h.index.tz_localize(None)
    res = {"ticker": tk, "currency": CCY[tk], "source": "Yahoo Finance（未复权收盘价）"}
    for y in range(2023, 2027):
        for q in range(1, 5):
            s = h[(h.index.year == y) & (((h.index.month - 1) // 3 + 1) == q)]
            if s.empty: continue
            res[f"{y}Q{q}"] = {"end": round(float(s["Close"].iloc[-1]), 4), "end_date": s.index[-1].strftime("%Y-%m-%d"),
                               "avg": round(float(s["Close"].mean()), 4), "days": int(len(s))}
    data[slug] = res
    print(slug, tk, "ok", len(res) - 3, "quarters")
    time.sleep(5)
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
