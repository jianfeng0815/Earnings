# 修复说明（info 修复代理用）

你负责按核验员的问题清单修复一家公司的 info。工作目录 `D:\Claude-Workspace\Earnings`。先读 `specs/extract_spec.md` 第 2 节和 `specs/agent_brief.md`。

输入：`work/checks/<slug>_verify_info.json` 的 issues（ref 形如 `info#N`，N 是合并后 `work/extract/<slug>/info.json` 中 items 的下标，从 0 开始）。

做法：
1. 先跑 `python -I tools/validate_extract.py <slug> info` 重新合并，确认 info.json 与 parts 一致，再定位每条 info#N 对应 parts/info_<q>.json 中的哪一条（按 q 与 text 匹配）。
2. 逐条处理：回原文核对核验员的意见。成立 → 按 fix 改 parts 文件（改文字/说话人/quote，或删除，或换成本季更有价值的另一条事实）；不成立 → 不改，记下理由。
3. "分析"条：只能使用本季度材料中的事实，不能用季度结束之后的事件解释本季。
4. 改完跑校验到 0 错误。
5. 写 `work/checks/<slug>_fix_info.json`：`[{"ref":"info#N","action":"fixed|deleted|replaced|rejected","note":"..."}]`，覆盖每一个 issue。

只改 `work/extract/<slug>/parts/info_*.json`。回报 ≤8 行。
