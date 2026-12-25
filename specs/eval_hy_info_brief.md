# HY 评测：要点抽取代理说明

工作目录 `D:\Claude-Workspace\Earnings`。先读 `specs/extract_spec.md` 第 2 节、`specs/quarter_brief.md`。

## 任务范围
只写 **2026Q1、2026Q2、2026Q3** 三个季度的要点：
`work/eval_hy/extract/<slug>/parts/info_2026Q1.json`、`info_2026Q2.json`、`info_2026Q3.json`（每季数组，最多 8 条）。
按季度顺序处理，写完一季再做下一季，跨季去重。不要写 `work/extract/`、不要改 tools/specs。

## 硬规则（同正式流程）
- 每条 ≤80 字符，一句话：主体 + 具体数字或事件 + 时间；中文写。
- 每季上限：产品数据 3、新品管线 2、战略指引 2、业绩会问答 2、分析 2；合计 ≤8。
- 不写榜单/名次/第三方机构数字（含 Sensor Tower、iOS 畅销榜、Steam 愿望单等）。
- 不复述财务表里一眼可见的收入/利润/毛利率/同比；不写空话。
- 作品名一律放《》内，英文作品名先查官方中文名，查不到保留原名仍放《》。
- 所有非"分析"条目必须有原文原样 quote + file + page，且数字与 quote 一致；说话人、时间准确，不得把计划写成已发生，不得超出原文推断。
- "分析"条必须填 basis，因果由原文明确支持或从数字直接可得。

## 工具
`python -I tools/find.py <slug> "<正则>" [文件名片段] [上下文字符数]`
`python -I tools/page.py <slug> <文件名片段> <页码>`
`python -I tools/eval_validate.py <slug> info`（修到 0 错误）
