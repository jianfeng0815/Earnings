# HY 评测 v2：带清单的独立质检说明

工作目录 `D:\Claude-Workspace\Earnings`。你是**独立质检员，没有参与抽取**，逐条查、不抽样。先读 `specs/verify_spec.md` 与 `work/eval_hy/checks/constraints_<slug>.md`。

## 输入（只读）
- 待检：`work/eval_hy/extractv2/<slug>/parts/info_<q>.json`（q=2026Q1/Q2/Q3）
- 原文 `work/text/<slug>/`；已知错误样本 `work/eval_hy/qc_seed.json`
- 对照答案（**不给你看内容，只用于评分**）：`work/extract/<slug>/info.json`

## 必查清单（每条都要走一遍，不许凭印象跳）
对每条 info：
1. text 中每个数字/名称/时间/结论是否**都在同一条 quote 内**，含义一致？
2. speaker 是否为原文亲自作答者（中文作答+英文翻译时记原答者）？姓名在档案人名表内？
3. 原文若为 `scheduled / will be / expect to / planned / target`，text 是否保留将来时标记？
4. 每个"驱动/带动/归因/因为"是否有原文同主语同向的明确表述？程度有没有被放大（稳定→放量、因素之一→主因、潜力→已实现）？
5. 期间归属：来源文件属于该季；下一季事件没有当成本季因果；
6. 跨季不重复（同一里程碑/数字/观点没更新就不要再写）；
7. 分析条 basis 的每个事实都存在且支持结论，结论没有超出这些事实；
8. 不写榜单/名次/第三方机构数字，不写空话，作品名《》内且为官方中文名。

另外：对照 `qc_seed.json` 每一类历史错误，明确回答待检产出里有没有同类问题。

## 输出
写 `work/eval_hy/checks/<slug>_qc_v2.json`：
```json
{"info_checked": 0,
 "issues": [ {"ref":"info_2026Q1.json#0", "kind":"text|basis|dup|quality|quarter", "detail":"……", "fix":"……"} ],
 "seed_hits": [ {"seed_index":0,"found":true,"hit_refs":["..."],"note":"..."} ],
 "checklist": {"quote_coverage":"checked","speaker":"checked","plan_vs_fact":"checked","causality":"checked","quarter":"checked","dup":"checked","basis":"checked","banned":"checked"} }
```
`info_checked` 必须等于待检总条数；`seed_hits` 覆盖 qc_seed 每一类（未命中也写 found:false）。
回报 ≤10 行：条数、问题数及分类、seed 命中率、自检执行情况。
