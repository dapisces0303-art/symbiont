# 巡检 — 彗行 harness 自代谢机制

> **唯一职责**：让彗行体系**最小化人工介入也能保持新鲜**——分身自动扫描 + 出报告；🔴 修复仍需达理审完手动 commit（保守策略 · 协作约定 #1 加强版 Generator-Evaluator 分离）。
> **不装**：自动修复决断（保守策略 · 由达理 reviewer 决断后手动 commit）；具体修复历史（→ `git log` 是真源）。
> 设计来源：2026-05-26 学习 harness-engineering 三篇 + 达理"防腐机制非常重要，最好不需要人介入"。

## 一、为什么需要

文档腐烂是必然的（业界数据：23% 政府/新闻网页含死链）。彗行体系已 8 支柱 + 多层引用，靠人工 grep 维护不可持续。**让分身 7×24 跑扫描 + 出报告**，达理只需消化报告。

三件原本独立的事，统一为一套 pipeline：

| 子任务 | 频率 | 关注点 |
|---|---|---|
| [防腐](防腐.md) | 每天 | 死链 / 契约路径 / 关键术语一致性 |
| [体检](体检.md) | 每月 | 8 支柱成熟度评分（QUALITY_SCORE） |
| [harness 审视](harness审视.md) | 模型升级时 | 是否仍 load-bearing / 借鉴外部学习的落地机会 |

## 二、触发矩阵

| 触发源 | 频率 | 跑什么 | 谁来跑 |
|---|---|---|---|
| **分身 cron**（OpenClaw 阿里云 · 已有基础设施） | 每天 03:00 | 静态扫描（防腐全套） | shell 脚本 |
| **分身 cron** | 每月 1 号 03:00 | 体检（QUALITY_SCORE 评分） | shell 脚本 + 简单评分函数 |
| **达理说"巡检一下"** | 手动 | 全套 + 智能层 reviewer agent 决断 | 本地 Claude Code skill |
| **模型升级事件** | 事件 | harness 审视 | 本地 Claude Code skill |
| **git pre-commit hook**（暂不引入） | 提交时 | 改动文件的契约校验 | 待评估 |

## 三、分级修复策略（保守）

> 协作约定 #1 加强版要求 Generator-Evaluator 分离——巡检不自动 heal，只产报告。

| 等级 | 性质 | 行动 |
|---|---|---|
| 🔴 | 死链 / 对外接口契约破损 / 用户级 @ 注入路径失效 | **必修**——报告里高亮，达理审完手动 commit |
| 🟠 | 关键术语并存（如"自觉性"和"元规则索引"同时出现） / 概念漂移 / 文件超期未维护 | **待评估**——达理调度 reviewer agent 决断后手动改 |
| 🟢 | hint / 可优化点 / 反哺机会（项目经验复现 ≥ 2 次） | **入 backlog**——不动，待达理空闲时主动消化 |

## 四、数据流

```
[分身 cron] ──cron──→ 巡检.sh
                          │
                          ├─ scan-deadlinks.sh    （shell）
                          ├─ scan-contracts.sh    （shell）
                          ├─ scan-concepts.sh     （shell）
                          └─ write-report.sh      （拼装结果）
                                  │
                                  ▼
                          [巡检日志.md] ←─ 追加一段
                                  │
                                  ▼
                          git commit + push
                                  │
                                  ▼
                          [本体 mac 下次 git pull] ──→ 达理看到报告 → 决断 → 手动改
```

## 五、与现有体系的整合

- **协作约定 #1 加强版**：🟠 级问题必须显式调度 [`reviewer` agent](../../.claude/agents/reviewer.md)，落实"Generator-Evaluator 分离"
- **协作约定 #13 主动 Context Reset**：长扫描跨多次会话时按 #13 留 handoff
- **演进.md § 2.3 6 路反哺**：巡检是「本体 ← 自我巡检」的代谢路径（与 项目彗行反哺 / 分身反哺 / 学习参考反哺 / 达理对话 并列）；对位 § 2.1 四环节模型的"摄入+排泄"双角色
- **对外接口.md**：巡检的输入源（要校验本表所有路径有效）
- **`git log` + 认知集**：自动巡检产出的报告**不写**进任何沉淀文件（不是体系演化）；只有达理审完后做的结构调整走正常 commit；其中抽出的**设计哲学**写入 [`../../项目彗行/经验沉淀/认知集.md`](../../项目彗行/经验沉淀/认知集.md)

## 六、Propose-Guard 闭环（升级方向 · 2026-05-27 立）

> 内化来源：[SimpleMem/EvolveMem](../../学习参考/self-evolving-agent/aiming-lab-simplemem-evolvemem.md) 的 `Evaluate→Diagnose→Propose→Guard` 四步闭环。
> 巡检从"检测+报告"两步升级为四步——**但保守策略不变**（Propose 不自动应用，仍由达理审完手动 commit）。

| 步骤 | 当前 | 升级目标 |
|---|---|---|
| **Evaluate** | scan.py 跑扫描 | 同左 + 计算 [`QUALITY_SCORE`](../QUALITY_SCORE.md) 当前快照 |
| **Diagnose** | 列出问题 | 列出问题 + 每个 🔴/🟠 标注**根因维度**（命名/结构/契约/术语 · 对位 [`refactor` 12 维清单](../重构/index.md)） |
| **Propose** | （缺） | 对 🔴/🟠 给出**具体修复建议**（如"`xxx.md` 第 N 行死链 → 应改为 `yyy.md`"），写入巡检日志 |
| **Guard** | （缺） | 修复**应用前**重跑 QUALITY_SCORE 预估，分数下降则不应用（达理决断） |

**与现有体系的关系**：
- 协作约定 #1 加强版：Propose 由巡检（Generator）出，Guard 由 reviewer agent / 达理（Evaluator）决断
- 协作约定 #14 harness 边用边减重：每次代谢循环主动审视"这个 harness 部件还需要吗"
- 演进.md § 2.1 四环节代谢模型：Propose-Guard 落实"排泄"环节的自演化

**实现层**：见 [`../../.claude/skills/harness-self-check/SKILL.md`](../../.claude/skills/harness-self-check/SKILL.md) § Propose-Guard。

## 七、实现层指针

- 工具特定实现：[`../../.claude/skills/harness-self-check/`](../../.claude/skills/harness-self-check/)
  - `scripts/scan.py` 防腐扫描
  - `scripts/compute-quality-score.{sh,py}` QUALITY_SCORE 评分（机械化 3 维）
  - `scripts/breathe.py` 主动呼吸（GitHub + arXiv 扫描 · 摄入环节）
- 分身入口（被 cron 调用）：
  - [`../../分身彗行/服务器/巡检.sh`](../../分身彗行/服务器/巡检.sh) 每天 03:00 防腐
  - [`../../分身彗行/服务器/呼吸.sh`](../../分身彗行/服务器/呼吸.sh) 每周日 04:00 主动呼吸
  - [`../../分身彗行/服务器/体检.sh`](../../分身彗行/服务器/体检.sh) 每月 1 号 03:00 QUALITY_SCORE 评分

> 本目录是**接口层 / 工具无关认知**，将来换 .cursor/.opencode/ 等工具，认知文件不动，只换 skill 实现。
