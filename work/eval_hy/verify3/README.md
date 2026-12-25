# 3 家对照测试：脚本 + 简单二选一，能不能替掉贵模型核验

## 为什么要做
用户只能用 HY4，还要继续跑其他公司。前两轮测试说明：数字抽取没问题，出问题的是「这条要点写得对不对」这种判断。
这次把判断改成「只能答是/否、还得抄出原句」的小问题，看便宜办法能抓出多少已知错误。

## 测试集
用 3 家**修复前**的 info.json 当输入（从 git 历史取回）：
- `snapshot/netease_prefix_info.json` — 86 条（778d46a）
- `snapshot/roblox_prefix_info.json` — 88 条（61b6b0a）
- `snapshot/tencent_prefix_info.json` — 79 条（778d46a）

标准答案 = `work/checks/<slug>_verify_info.json` 里 Opus 首轮核验报出的问题：
netease 29、roblox 28、tencent 15，合计 72（text 44 / basis 12 / dup 12 / quality 4）。
其中腾讯的核验记录是 87 条版本，#85/#86 不在 79 条测试集里，比对时要排除。
reverify / fix2 / fix3 记录属于后续轮次，不计入本轮标准答案。

## 输入
`packs/` 253 个证据包，由 `tools/build_evidence_packs.py` 生成，每包含：
条目 text / quote / speaker / basis、标注页原文前后 1800 字、
同产品其他季度条目、同季其他条目、档案里的作品名和人名行、C1–C7 七个小问题。

## 作答
`answers/<slug>.jsonl`，一行一个包，字段见 `specs/evidence_answer_spec.md`。
只用本包里的证据，不读其他文件、不查网、不改条目。

## 判分
`tools/score_evidence_answers.py`：
1. 脚本复核答案是否与证据自洽（答「是」却抄不出要求的句子 → 判无效）。
2. 把结果按 `info#N` 对齐 72 个已知问题，算抓到多少、漏了哪些、误报多少。
