# HY 4.1 评测隔离区

- 原文：`work/text/<slug>/`（只读，与正式流程相同）
- 指标表：`work/eval_hy/extract/<slug>/parts/metrics.json`（已给定，评测只比抽数/要点/质检，不比建指标表）
- 产出：`work/eval_hy/extract/<slug>/parts/facts_<q>.json`、`info_<q>.json`
- 校验：`python -I tools/eval_validate.py <slug> facts|info`（只写评测区）
- 标准答案：`work/eval_hy/answer_key.json`（正式流程已独立核验的 2026Q1–Q3 自有 facts）
- 对比：`python -I tools/eval_compare.py <slug>`
- 已知质检标准答案：`work/checks/<slug>_verify_info.json`（Opus 独立核验发现的要点问题清单）
