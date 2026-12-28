"""Kingsoft 官方季度业绩公告的指标合同（用于「一家一季」逐季取数）。

金额单位统一为百万元人民币：公告财务摘要/损益表以人民币千元列示，
故取数时 factor=1e-3；每股盈利单位人民币元，factor=1。
口径一律为单季（截至该季末止三个月），上年同期值可标 prior。
"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q

METRICS = [
    ("rev", "营业收入（单季）", "百万元人民币", "损益", "A1: 收益 2,438,536 2,419,177"),
    ("rev_office", "办公软件及服务收入（单季）", "百万元人民币", "分部", "A1: 辦公軟件及服務 1,766,388 1,521,263"),
    ("rev_game", "网络游戏及其他收入（单季）", "百万元人民币", "分部", "A1: 網絡遊戲及其他 672,148 897,914"),
    ("op_profit", "营运溢利（单季）", "百万元人民币", "损益", "A1: 營運溢利 387,662 276,827"),
    ("np_parent", "母公司拥有人应占溢利/（亏损）（单季）", "百万元人民币", "损益", "A1: (204,097) 213,057"),
    ("adj_np_parent", "经调整母公司拥有人应占净溢利（单季）", "百万元人民币", "损益", "A1: 300,614 268,850"),
    ("eps_basic", "每股基本盈利（单季）", "人民币元", "股本", "A1: 每股基本盈利 0.15 0.31"),
    ("eps_diluted", "每股摊薄盈利（单季）", "人民币元", "股本", "A1: 每股攤薄盈利 0.15 0.29"),
    ("wps_mau", "全球WPS Office月活跃设备数（期末）", "百万", "运营KPI", "A2: 全球WPS Office月活躍設備數 678 669"),
    ("cash_resources", "集团现金资源（期末）", "百万元人民币", "资产负债与现金", "A3: 本集團現金資源為人民幣27,462.3百萬元"),
    ("rev_wps_personal", "WPS个人业务收益（单季）", "百万元人民币", "分部", "A3: WPS個人業務收益為人民幣1,050百萬元"),
    ("rev_wps_365", "WPS 365业务收益（单季）", "百万元人民币", "分部", "A3: WPS 365業務收益為人民幣270百萬元"),
    ("rev_wps_software", "WPS软件业务收益（单季）", "百万元人民币", "分部", "A4: WPS軟件業務收益 414"),
]
CALC = [
    ("rev_yoy", "营业收入同比", "%", "损益", {"type": "yoy", "of": "rev"}),
    ("opm", "营运利润率", "%", "损益", {"type": "ratio", "num": "op_profit", "den": "rev"}),
]

def main():
    ms = [{"id": i, "label": l, "unit": u, "section": sec, "calc": None, "source": src}
          for i, l, u, sec, src in METRICS]
    ms += [{"id": i, "label": l, "unit": u, "section": sec, "calc": c}
           for i, l, u, sec, c in CALC]
    p = Q.PARTS / "kingsoft" / "parts" / "metrics.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    Q.save(p, ms)
    print("KINGSOFT_CONTRACT", len(ms), "ids", Q.contract_ids("kingsoft"))

if __name__ == "__main__":
    main()
