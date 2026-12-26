"""Single source of truth for the HY4 earnings -> Excel pipeline.

Reads registry/companies.yaml (46-company roster), registry/name_alignment.yaml
(cloud/local directory names + source quality), and registry/quarters.yaml
(quarter window). No quarter list, company list, fiscal year or source boundary
is hardcoded in any downstream script.

usage (diagnostics): python -I tools/pipeline_config.py [slug ...]
"""
import json, pathlib, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = pathlib.Path("D:/Antigravity-workspace/Earnings/cache/raw_docs")
CATS = ("earnings", "presentation", "transcript")
# Third-party transcripts are only a locating hint, never a fact source (archive.yaml red line).
FACT_SOURCE_TYPES = ("官方", "交易所", "已私有化(2026-08)")
LOCATOR_ONLY_TYPES = ("第三方转译", "官方音频·需转译")
# Sheet titles of the delivered 11-company workbook are the regression contract; keep them verbatim.
SHEET_NAMES = {"sony": "Sony", "microsoft": "微软", "ea": "EA", "taketwo": "Take-Two",
               "roblox": "Roblox", "krafton": "Krafton", "ubisoft": "育碧"}


def qseq(a, b):
    """All calendar quarters from a to b inclusive, e.g. 2023Q1..2026Q3."""
    ya, qa = int(a[:4]), int(a[-1]); yb, qb = int(b[:4]), int(b[-1])
    out = []
    y, q = ya, qa
    while (y, q) <= (yb, qb):
        out.append(f"{y}Q{q}")
        q += 1
        if q == 5: y, q = y + 1, 1
    return out


class Config:
    def __init__(self):
        cfg = yaml.safe_load((ROOT / "registry/quarters.yaml").read_text(encoding="utf-8"))
        self.base_first = str(cfg["base_first"])
        self.main_first = str(cfg["main_first"])
        self.last = str(cfg["last"])
        self.QS = qseq(self.base_first, self.last)
        self.QMAIN = qseq(self.main_first, self.last)
        self.COL0 = 4
        self.SECTIONS = ["损益", "分部", "运营KPI", "产品", "资产负债与现金", "股本"]
        self.INFO_TYPES = ["产品数据", "新品管线", "战略指引", "业绩会问答", "分析"]
        comp = yaml.safe_load((ROOT / "registry/companies.yaml").read_text(encoding="utf-8"))["companies"]
        align = yaml.safe_load((ROOT / "registry/name_alignment.yaml").read_text(encoding="utf-8"))
        self.companies = {c["slug"]: dict(c) for c in comp}
        self.align = {c["slug"]: c for c in align["companies"]}
        for c in align.get("cloud_only_dirs", []): self.align.setdefault(c["slug"], c)
        assert len(self.companies) == 46, len(self.companies)
        for s, c in self.companies.items():
            mm, dd = str(c["fiscal_year_end"]).split("-")
            assert int(mm) in (3, 6, 9, 12) and int(dd) in (28, 30, 31)
            assert c["reporting"] in ("quarterly", "quarterly_cumulative",
                                      "quarterly_sales_semiannual_profit", "semiannual")
            c["fy_end"] = int(mm)
            c["raw_dir"] = self.local_dir(s, "earnings")
            a = self.align.get(s, {})
            c["config_name"] = a.get("config_name", c["name_cn"])
            c["cloud_dirs"] = a.get("cloud_dirs", {})
            c["source_types"] = {k: (v or {}).get("type", "") for k, v in a.get("urls", {}).items()}

    def local_dir(self, slug, cat):
        """Local raw_docs company directory; slug is the default, with checked aliases."""
        alias = {"kakaogames": "kakao_games", "pearlabyss": "pearlabryss", "shiftup": "shift_up"}
        return alias.get(slug, slug)

    def expect(self, slug, cat):
        """Which categories the registry says this company has (cloud dirs / config urls)."""
        c = self.companies[slug]
        cd = c["cloud_dirs"]
        if cat in cd: return True
        st = c["source_types"]
        key = {"earnings": "财报原文", "presentation": "业绩会PPT", "transcript": "逐字稿"}[cat]
        return bool(st.get(key)) and st[key] not in ("", "已私有化(2026-08)")

    def source_ok(self, slug, cat):
        """True when this category's source may be used as fact evidence."""
        c = self.companies[slug]
        key = {"earnings": "财报原文", "presentation": "业绩会PPT", "transcript": "逐字稿"}[cat]
        t = c["source_types"].get(key, "")
        return t in FACT_SOURCE_TYPES

    def reg(self, slug):
        """(sheet title, fiscal year end month, currency) for build_model.py."""
        c = self.companies[slug]
        return SHEET_NAMES.get(slug, c["name_cn"]), c["fy_end"], c["currency"]

    def period_label(self):
        return f"{self.main_first}–{self.last}"

    def as_dict(self):
        return {"base_first": self.base_first, "main_first": self.main_first, "last": self.last,
                "QS": self.QS, "QMAIN": self.QMAIN, "companies": len(self.companies)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    c = Config()
    print(json.dumps(c.as_dict(), ensure_ascii=False))
    for s in (sys.argv[1:] or sorted(c.companies)):
        x = c.companies[s]
        print(s, c.reg(s), x["reporting"], "dir=" + x["raw_dir"],
              "expect=" + "".join(k[0].upper() if c.expect(s, k) else "-" for k in CATS),
              "src=" + json.dumps({k: c.source_ok(s, k) for k in CATS}, ensure_ascii=False))
