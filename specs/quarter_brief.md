# 要点抽取说明（公司 × 年度 代理用，年内按季度顺序处理）

你负责**一家公司一个年度内的各季度**（按时间顺序逐季处理，每季写完再做下一季）。工作目录 `D:\Claude-Workspace\Earnings`。开工前按顺序读：

1. `specs/extract_spec.md`（规则，尤其第 2 节要点规则和 6b 不写榜单）
2. `registry/profiles/<slug>.md`（公司档案：指标表、财年映射、单位、官方中文名、人名、已知问题）
3. `work/intake/<slug>.json` 中本季的材料清单、`work/intake/<slug>_review.json` 中的问题，以及 `registry/intake_exclusions.json`（**列在这里的文件不得作为本期数字来源**）
4. **之前季度**已写的要点：`work/extract/<slug>/parts/info_*.json` 里已存在的文件（只用于去重：同一事实/观点数字没变就不要再写）。年内你自己写过的季度也要对照。

工具：`python -I tools/find.py`、`python -I tools/page.py`（用法见 `specs/agent_brief.md`）。纯图片的 PDF/PPT 页面需要时用 PyMuPDF 渲染成 PNG 后用 Read 看图（`python -c "import fitz;d=fitz.open(p);d[i].get_pixmap(dpi=110).save(out)"`，图片放 work/checks/_tmp/）。

## 作品名规则（硬性）

所有作品名一律放在《》中，不论中文还是英文原名。英文作品名必须先查官方中文名（Steam 国区、发行商官方中文站），查到就用中文名；确认没有官方中文名的保留原名、仍放在《》中，并在回报里列出"原名 + 查证来源"，由总控登记到公司档案。**不得为了绕过检查而去掉书名号。**

## 你要产出

- 只写 `work/extract/<slug>/parts/info_<季度>.json`（每季一个文件，最多 8 条）。数字由另一个代理负责，不要写 facts / metrics。

## 完成标准

`python -I tools/validate_extract.py <slug> info` 中**你负责的季度** 0 错误；再跑 `python -I tools/precheck_info.py <slug>`，你负责季度相关的 ERR 必须清零（英文作品名：查到官方中文名就改用中文名；确认没有官方中文名的，把原名和查证来源写进回报，由总控登记到档案）。

## 回报（≤8 行）

条数；本季原文异常（文件不符、缺失、口径变化、重述）；指标表建议；遇到档案里没有的英文作品名或人名（列出，供档案更新）。
