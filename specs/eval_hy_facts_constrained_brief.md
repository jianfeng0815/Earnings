# HY 评测 v2：带限定与指示的数字抽取说明

工作目录 `D:\Claude-Workspace\Earnings`。先读 `specs/extract_spec.md` 第 1、1c 节与 `specs/eval_hy_facts_brief.md`，再读 `work/eval_hy/checks/constraints_<slug>.md`（本公司经验规则，必须执行）。

## 任务范围
只抽 2026Q1/2026Q2/2026Q3 三季**本期自有数字**。指标表已给定在 `work/eval_hy/extractv2/<slug>/parts/metrics.json`（不要改）。只写 `work/eval_hy/extractv2/<slug>/parts/facts_<q>.json`。

## 额外限定（针对上一轮发现的问题）
1. **只抽反映当季的那一列**：财报若同时给出本期单季列与半年/九个月累计列，**只抽本期单季**（NetEase 的 Q2/Q3 公告有 YTD6/YTD9 累计列，不要抽）。任天堂按财年映射：2026Q1=YTD12、2026Q2=Q、2026Q3=YTD6。
2. **期末股数 vs 加权平均股数**：只有期末已发行在外股数才能填 `shares_out`；利润表里的 Basic/Diluted 加权平均股数不算，跳过。
3. **不推导**：原文没直接给出的计数（如百万级作品数）不要数标题算出来。
4. 不抽同比基数、不抽 `restated_in` 对照值；同一 (m,q,kind) 只一条。
5. 每写完一季跑 `python -I tools/eval_validate_v2.py <slug> facts`，修到 0 错误再做下一季。校验器报"metric X: no facts"属于该季原文确实未披露的指标行，不要为了归零去造数或推导，在回报里列出即可。

## 工具
`python -I tools/find.py`、`python -I tools/page.py`（用法见 `specs/agent_brief.md`）。

回报 ≤10 行：三季条数、校验结果（含无 facts 的指标行）、原文异常。
