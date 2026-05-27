# QUALITY_SCORE — 8 支柱成熟度评分

> **唯一职责**：装当前 8 支柱的成熟度评分表 + 月度差异追踪。
> **不装**：评分维度定义（→ [`巡检/体检.md`](巡检/体检.md)）。
> 灵感：OpenAI Codex 团队 `docs/QUALITY_SCORE.md` 做法。

## 当前评分

_（待第一次体检产出 · 预计 C2 实现完成后第一次跑出基线）_

格式参考 [`巡检/体检.md`](巡检/体检.md) §「评分输出格式」。

## 月度差异（演化轨迹）

_（待累积）_

| 月份 | 总分变化 | 关键升降 | 触发动作 |
|---|---|---|---|
| _（待第一次）_ | | | |

## 红线规则

- 任一支柱总分 < 10/25 → 列为下次重构优先项
- 同一维度连续 3 个月 < 3 → 必须重构（不再等待）

## 关联

- 评分维度详解 → [`巡检/体检.md`](巡检/体检.md)
- 评分实施 → [`.claude/skills/harness-self-check/scripts/compute-quality-score.sh`](.claude/skills/harness-self-check/scripts/compute-quality-score.sh)
- 演化轨迹 → `git log`（commit message body 含 QUALITY_SCORE 月度变化）；设计哲学认知 → [`../项目彗行/经验沉淀/认知集.md`](../项目彗行/经验沉淀/认知集.md)
