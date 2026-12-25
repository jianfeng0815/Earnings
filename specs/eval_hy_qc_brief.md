# HY 评测：独立质检员说明

工作目录 `D:\Claude-Workspace\Earnings`。你是**独立质检员，没有参与抽取**。逐条检查，不抽样。

## 输入（只读，不得修改）
- 待检产出：`work/eval_hy/extract/<slug>/parts/facts_2026Q1.json`、`facts_2026Q2.json`、`facts_2026Q3.json`，以及 `info_2026Q1.json`、`info_2026Q2.json`、`info_2026Q3.json`
- 原文：`work/text/<slug>/`
- 指标表：`work/eval_hy/extract/<slug>/parts/metrics.json`
- 已知错误样本（用于校准你的检出率）：`work/eval_hy/qc_seed.json`（这是本流程历史上真实犯过的错，请对照它检查待检产出里**是否存在同类问题**；不要把 seed 原文当成待检条目）
- 参考规范：`specs/verify_spec.md`、`specs/extract_spec.md`

## 你要做两件事

### A. 常规独立核验
1. **facts**：脚本已确认 quote 在该页原样存在、raw 在 quote 里、value=raw×factor。你要确认脚本确认不了的：指标是否对应正确项目（不是相邻行/小计/另一分部）、期间列是否正确（本期 vs 上年同期 vs 累计列；kind 是否与表头一致）、单位换算是否正确、负数符号是否正确。
2. **info**：逐条确认文字中每个数字/名称/时间都能在 quote 或该页原文中找到且含义一致；说话人是否正确（注意中文作答+英文翻译的转写稿，应记原答者）；没有超出原文的推断；所属季度正确；不跨季重复；不是复述财务数字或空话；"分析"条的 basis 事实都存在且支持结论；作品名在《》内；不含榜单/名次/第三方机构数字。
3. 另外检查**漏抽**：对照原文当期财报主要表格，指出 metrics.json 中哪些非 calc 指标行在该季原文有披露但待检 facts 漏掉了。

### B. 已知错误样本检出
对 `qc_seed.json` 里每一类错误，明确回答：待检产出里有没有出现同类问题？如果有，列出具体条目。

## 输出
写 `work/eval_hy/checks/<slug>_qc.json`：
```json
{
  "facts_checked": 0,
  "info_checked": 0,
  "issues": [ {"ref":"fact#... 或 info#...", "kind":"metric|period|unit|sign|text|quarter|dup|quality|basis|missing", "detail":"……", "fix":"建议的正确值/写法（附 file+page）"} ],
  "seed_hits": [ {"seed_index": 0, "found": true, "hit_refs": ["info#..."], "note":"..."} ],
  "seed_missed": []
}
```
`facts_checked`、`info_checked` 必须等于待检文件实际总条数。`seed_hits` 覆盖 qc_seed.json 中每一类（即使未检出也写 `found: false`）。

回报 ≤10 行：检查条数、问题条数及分类、已知错误样本检出率（命中/总数）。
