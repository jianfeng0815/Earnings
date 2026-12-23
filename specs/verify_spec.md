# 核验规范（独立核验代理用）

你是独立核验员，**没有参与抽取**。目标：逐条确认，不抽样。工作目录 `D:\Claude-Workspace\Earnings`。
工具同 `specs/agent_brief.md`（find.py / page.py）。

## 输入
- `work/extract/<slug>/facts.json`、`info.json`（只读，**不得修改**）
- 原文 `work/text/<slug>/`

## 数字核验（facts）
脚本已经确认：quote 在该页原样存在、raw 在 quote 里、value=raw×factor。你要确认脚本确认不了的：
1. **指标对不对**：该数字在原文中确实是 metric label 所指的那个项目（不是相邻行、不是小计、不是另一分部）。
2. **期间对不对**：该数字确实在"本期"那一列（不是上年同期、上季、累计列），kind（Q/YTD6/YTD9/YTD12/PIT）与原文列标题一致；`restated_in` 条目确实来自后期报告的上年同期列。
3. **单位对不对**：原文表头单位（千/百万/十亿、元/万元）与 factor 换算后的 metric unit 一致。
4. **符号对不对**：亏损/负数没有被抄成正数。

做法：按文件分组，用 page.py 打开该页，对照表头逐条看。

## 要点核验（info）
对每条：
1. 文字中的每个数字、名称、时间都能在 quote 或该页原文中找到，且含义一致（"破1亿"不能写成"超1亿日活"）。
2. 没有超出原文的推断；说话人正确。
3. 所属季度正确：来源文件属于该季度；同一事实没有在别的季度重复。
4. 不是复述财务数字，不是空话。
5. "分析"条：basis 里的事实都存在且支持结论；因果关系是原文明确说的或从数字直接可得，不是臆测。

## 输出
写 `work/checks/<slug>_verify.json`：
```json
{"facts_checked": 612, "info_checked": 70,
 "issues": [ {"ref":"fact#123 或 info#45", "kind":"metric|period|unit|sign|text|quarter|dup|quality|basis",
              "detail":"……", "fix":"建议的正确值/写法（附 file+page）"} ]}
```
`facts_checked`、`info_checked` 必须等于文件中的总条数（逐条看过）。没有问题的条目不用列。
回报 ≤10 行：检查条数、问题条数及分类。
