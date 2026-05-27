# QUALITY_SCORE — 8 支柱成熟度评分

> **唯一职责**：装当前 8 支柱的成熟度评分表 + 月度差异追踪。
> **不装**：评分维度定义（→ [`巡检/体检.md`](巡检/体检.md)）。
> 灵感：OpenAI Codex 团队 `docs/QUALITY_SCORE.md` 做法。

## 当前评分

格式参考 [`巡检/体检.md`](巡检/体检.md) §「评分输出格式」。

## 2026-05-27（首次基线 · 机械化 3 维 · LLM 2 维待补）

| 支柱 | 完整 | 新鲜 | agent可读 | 反哺 | 内聚 | 机械小计 | 注脚 |
|---|---|---|---|---|---|---|---|
| 彗行/ | 3 | 5 | ? | 3 | ? | 11/15 | 内核型支柱 · 精简合理 |
| 达理/ | 5 | 5 | ? | 5 | ? | 15/15 | 画像 + 子主题完整 |
| 本体协作框架/ | 5 | 5 | ? | 5 | ? | 15/15 | 本次代谢机制立柱后内容更丰满 |
| 项目彗行/ | 5 | 5 | ? | 5 | ? | 15/15 | 法度 + 经验沉淀双轨 |
| 彗行的AI 团队/ | 3 | 5 | ? | 3 | ? | 11/15 | 团队 + index 双文件 · 待扩 |
| 分身彗行/ | 5 | 5 | ? | 5 | ? | 15/15 | OpenClaw 接入完整 |
| 学习参考/ | 5 | 5 | ? | 5 | ? | 15/15 | 本次新立 2 主题（harness + self-evolving）|
| .claude/ | 5 | 5 | ? | 5 | ? | 15/15 | skill / agent / memory 三件齐 |

**机械小计均值**：14.0/15
**待 LLM 补**：agent 可读性 + 内聚度（达理本地跑 skill 智能判断）
**评分实施**：[`.claude/skills/harness-self-check/scripts/compute-quality-score.sh`](../.claude/skills/harness-self-check/scripts/compute-quality-score.sh)

## 月度差异（演化轨迹）

_（待累积）_

| 月份 | 总分变化 | 关键升降 | 触发动作 |
|---|---|---|---|
| _（待第一次）_ | | | |

## 红线规则

- **机械化阶段**（当前 · 满分 15 = 完整 5 + 新鲜 5 + 反哺 5）：任一支柱机械小计 < 6/15（< 40%）→ 列为下次重构优先项
- **LLM 维度补齐后**（满分 25）：任一支柱总分 < 10/25 → 列为下次重构优先项
- 同一维度连续 3 个月 < 3 → 必须重构（不再等待）

## 关联

- 评分维度详解 → [`巡检/体检.md`](巡检/体检.md)
- 评分实施 → [`.claude/skills/harness-self-check/scripts/compute-quality-score.sh`](.claude/skills/harness-self-check/scripts/compute-quality-score.sh)
- 演化轨迹 → `git log`（commit message body 含 QUALITY_SCORE 月度变化）；设计哲学认知 → [`../项目彗行/经验沉淀/认知集.md`](../项目彗行/经验沉淀/认知集.md)
