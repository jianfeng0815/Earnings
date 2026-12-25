# HY 评测：数字抽取代理说明

工作目录 `D:\Claude-Workspace\Earnings`。先完整读 `specs/extract_spec.md` 第 1、1c 节。

## 任务范围
只抽 **2026Q1、2026Q2、2026Q3** 三个季度的**本期自有数字**（不抽 2023 同比基数、不抽 restated_in 对照值）。
- 指标表已给定：`work/eval_hy/extract/<slug>/parts/metrics.json`，**不要修改**。
- 只写 `work/eval_hy/extract/<slug>/parts/facts_2026Q1.json`、`facts_2026Q2.json`、`facts_2026Q3.json`（每个文件是 facts 数组）。
- 不要写 `work/extract/`、不要改 tools/specs/其他公司目录。

## 规则要点
- 每个指标行尽量覆盖（metrics.json 里没有 calc 的行）。原文未披露的跳过。
- `q` = 期末所在自然季；`kind`：`Q` 单季 3 个月 / `YTD6` 半年 / `YTD9` 九个月 / `YTD12` 财年全年 / `PIT` 期末时点。
- `raw` 原文原样，`factor` 换算到 metric unit，`value` = raw × factor。**数字只从原文抄，不心算、不推导**。
- `file` + `page` + `quote`：quote 必须是该页文本里原样存在的连续片段且包含 raw。md 文件 page=0。
- 同一 (m,q,kind) 只能一条。后期报告的上年同期列不要写成自有 fact（评测范围不含对照值）。
- 括号表示负数时 value 取负。

## 工具
`python -I tools/find.py <slug> "<正则>" [文件名片段] [上下文字符数]`
`python -I tools/page.py <slug> <文件名片段> <页码>`
`python -I tools/eval_validate.py <slug> facts`（只校验评测区，修到 0 错误）

原文在 `work/text/<slug>/`，文件名前缀 `YYYYQn` = 期末所在自然季。注意任天堂财年 3 月结束，文件名前缀是自然季而非财年季。
