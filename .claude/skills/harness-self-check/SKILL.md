---
name: harness-self-check
description: 彗行 harness 自巡检：执行防腐扫描（死链 / 对外接口契约 / 用户级 @ 注入 / 废弃术语 / 文件新鲜度）+ QUALITY_SCORE 体检 + 模型升级后 harness 审视。触发：巡检 / 体检 / 防腐 / 看下健康 / harness 审视 / 跑下扫描。
---

# Harness 自巡检 skill

> 工具实现层 · 接口认知层在 [`本体协作框架/巡检/`](~/IdeaProjects/pisces/me/本体协作框架/巡检/index.md)（认知/方法论权威源，工具无关）。
> **保守策略**：本 skill 只产报告，不自动修复。修复由达理审完后手动 commit（落实协作约定 #1 加强版 Generator-Evaluator 分离）。

## 触发

达理说：**巡检 / 体检 / 防腐 / 看下健康 / harness 审视 / 跑下扫描**。

## 一键全扫

```bash
python3 ~/IdeaProjects/pisces/me/.claude/skills/harness-self-check/scripts/scan.py all
```

输出 markdown 报告到 stdout。可直接追加到 `本体协作框架/巡检/巡检日志.md`：

```bash
SCAN=~/IdeaProjects/pisces/me/.claude/skills/harness-self-check/scripts/scan.py
LOG=~/IdeaProjects/pisces/me/本体协作框架/巡检/巡检日志.md
python3 "$SCAN" all >> "$LOG"
```

## 单项扫描

```bash
python3 scan.py deadlinks    # 任务1 死链（🔴）
python3 scan.py contracts    # 任务2 对外接口契约路径（🔴）
python3 scan.py injection    # 任务3 用户级 @ 注入 + deploy.sh 路径（🔴）
python3 scan.py concepts     # 任务4 废弃术语（🟠）
python3 scan.py freshness    # 任务5 文件新鲜度 > 90天（🟢）
```

## 主要场景

| 场景 | 谁触发 | 在哪跑 | 后续 |
|---|---|---|---|
| **分身定时巡检**（每天 03:00） | 阿里云 cron | OpenClaw 服务器 | 产报告 → commit 巡检日志 → push |
| **达理手动触发** | "巡检一下" | 本地 mac Claude Code | 产报告 + 调度 reviewer 决断 🟠 级 |
| **模型升级后** | 模型升级事件 | 本地 mac Claude Code | 全扫 + 跑 [`harness审视.md`](~/IdeaProjects/pisces/me/本体协作框架/巡检/harness审视.md) 5-Pass |
| **大重构完成后** | refactor skill 阶段三 | 本地 mac Claude Code | 验证全清 + commit 巡检日志 |

## 分级修复策略（必读）

| 等级 | 性质 | 行动 |
|---|---|---|
| 🔴 | 死链 / 契约破损 / @ 注入失效 | **必修**——达理审完后手动 commit |
| 🟠 | 废弃术语 / 概念漂移 | 调度 [`reviewer` agent](~/IdeaProjects/pisces/me/.claude/agents/reviewer.md) 决断后手动改 |
| 🟢 | 新鲜度 hint | 入 backlog（不动 · 待达理空闲消化） |

**禁止行为**：本 skill **不能**自动 commit 业务文件修复（违反保守策略 + 协作约定 #1 加强版）。只能 commit 巡检日志本身（属于代谢轨迹）。

## Propose-Guard 闭环

> 认知/方法论权威源在 [`本体协作框架/巡检/index.md`](~/IdeaProjects/pisces/me/本体协作框架/巡检/index.md) § 六 Propose-Guard 闭环（含 Evaluate→Diagnose→Propose→Guard 四步对位表 + 与协作约定 #1 / #14 的关系）。
> 本节是工具实现层补充——执行层细节。

**实现关键约束**：
- `scan.py` 当前只覆盖 Evaluate（扫描）+ 部分 Diagnose（列出问题）；Propose 和 Guard 升级**待落地**
- Propose 写入巡检日志格式：在 🔴/🟠 项下追加 `**Propose**: <具体修复>` 行
- Guard 实现：应用修复前调 `QUALITY_SCORE` 评分函数（待写）做前后对比
- **保守原则**：所有 Propose 不自动执行——产到巡检日志、达理审完手动 commit

## 详细机制

按需加载：[`reference.md`](reference.md)（算法细节 / 维护规则 / 误报处理 / 添加新扫描任务）
