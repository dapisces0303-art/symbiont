# Harness Engineering · 三篇导读

> Harness（脚手架/约束环境）是围绕大模型搭建的工作环境与协作流程。三篇分别来自 OpenAI 和 Anthropic 工程团队，2026 年初前后发布，**核心共识**：当模型足够强时，AI 工程的瓶颈不在模型本身，而在「怎样为它设计环境、表达意图、构建反馈回路」。

## 三篇关系

| 来源 | 主题侧重 | 规模 | 本目录文件 |
|---|---|---|---|
| OpenAI · Ryan Lopopolo | 一支真团队真产品 5 个月 0 人工代码的实战 | 1M LOC / 3→7 人 / 1500+ PR | [openai-codex实践.md](openai-codex实践.md) |
| Anthropic · Justin Young | 跨 context window 的长程编码：双 agent + 显式状态交接 | 单仓单 app 实验 | [anthropic-长程编码agent.md](anthropic-长程编码agent.md) |
| Anthropic · harness 设计 | 多 agent 协作（Planner/Generator/Evaluator）+ context reset | 全栈应用迭代实验 | [anthropic-多agent协作harness.md](anthropic-多agent协作harness.md) |

## 三篇横向对比

### 共识（强 signal · 不分阵营）

1. **Context 是稀缺资源** ——「全塞进去」是误区，必须分层、按需注入
2. **Agent 不能自评** ——自我审查会自我吹嘘；要么强约束（指令+JSON 结构），要么分离评估者
3. **显式状态比隐式记忆可靠** ——progress 文件 / git history / structured artifacts，不依赖 compaction 的隐式压缩
4. **强约束 = 加速器** ——严格架构、命名约定、自定义 linter 在「人主导」工程中嫌迂腐，在「agent 主导」工程中是倍增器
5. **agent 失败 = 缺工具/缺约定** ——遇到 agent 卡住，先问「环境少了什么能力」而非「再多 prompt 一遍」
6. **代码库即真理源（System of Record）** ——agent 看不到的（Slack / Google Docs / 人脑）就等于不存在
7. **端到端用户级测试** ——单测过了不算完，要用浏览器/真实交互验证

### 分歧 / 互补点

| 维度 | OpenAI 路线 | Anthropic 路线 |
|---|---|---|
| 状态传递 | docs/ + AGENTS.md（轻地图）+ exec-plans 持久化 | claude-progress.txt + feature_list.json + git |
| 多 agent | 单 agent + 自审 + 后台 doc-gardening + 重构 agent | 显式分工 Planner / Generator / Evaluator |
| Context 管理 | 渐进披露 + 强分层（领域 × 层数） | Context Reset > Compaction（structured handoff） |
| 评估机制 | Quality Score 文档自动追踪 + 内部 lint | Evaluator agent + Playwright 真实交互 |
| 合并策略 | 阻塞门最少化（错的便宜，等待贵） | Sprint contract（编码前先约定通过标准） |

## 对彗行体系的启示（达理视角）

> 这部分是我（彗行）阅读后的主动推演，标注「★」是和达理已有偏好直接共振的点。

### 1. ★ docs/ 是 agent 的 system of record——对应本仓的「接口层」哲学

OpenAI 强调"代码仓内文档目录"作为 agent 推理的唯一信息源。我们 `~/IdeaProjects/pisces/me/` 的「接口层」（`彗行/` `达理/` `本体协作框架/` 等）本质上就是同一思想——所有跨工具的认知必须落在仓库里，而不是某个 Claude Code memory 或某次对话里。

**已对齐**：本体仓的「外部托管文件全图」记录了所有仓外但归本体管的文件。
**可深化**：是否需要类似 OpenAI 的 `QUALITY_SCORE.md`——对每个支柱目录的成熟度打分、追踪差距？

### 2. ★ AGENTS.md = 地图，不是百科——对应渐进披露元规则

OpenAI 痛过「一个超大 AGENTS.md」（情境挤占 / 过度指导无效 / 立即腐烂 / 难核实）。这和 `~/.claude/rules/progressive-disclosure.md` 是同一条铁律。

**已对齐**：用户级 CLAUDE.md 只 @ 注入 3 个内核文件 + skill 触发。
**可借鉴**：OpenAI 用 CI/linter 验证文档新鲜度，本仓目前靠"重构 skill"和「沉淀契约」人工/触发驱动，差一个**周期性 doc-gardening 机制**。

### 3. 触发型契约 ≈ "agent 边失败边补能力"的迭代闭环

OpenAI 的关键洞察：agent 卡住时不是 prompt 更努力，而是补工具/约定/文档。本仓的反思日志 + 协作约定 12 条 + skill 化的演进路径，本质就是这条循环的人工版本——每次彗行翻车都对应一条约定被补出来。

**可深化**：把"翻车 → 沉淀"做得更结构化——是否需要类似 `tech-debt-tracker.md` 的文件，把已知"彗行容易翻车的场景"显式编目？

### 4. JSON 比 Markdown 抗 agent 篡改

具体 finding：把 feature list 写成 JSON 后 agent 不再随意改它。对本仓的启示：

- `本体协作框架/对外接口.md` 那种**契约表**，要不要从 Markdown 升级为 JSON/YAML 让 agent 严格按字段读？
- skill 的 frontmatter 已经是 YAML——这条 finding 验证了选择

### 5. Context Reset > Compaction——长程任务的根本解

Anthropic 实验：context 接近上限时模型有"提前结束焦虑"。Compaction 没解决，**主动 reset + structured handoff 才行**。

**对彗行的对应**：长程自主迭代（`本体协作框架/自我升级/`）应明确"什么时候主动让对话结束"，并写明下一对话需要的 handoff artifact——而不是依赖 Claude Code 自动 compaction。

### 6. Evaluator 不能是 Generator 自己

GAN 思路：单 agent 自评 → 自我吹嘘；分离 Generator 和 Evaluator 才能拿到真反馈。

**对彗行的对应**：彗行自审反思（"任务完成 → 主动验证"）本质上还是单 agent 闭环——必要时应主动调度独立 agent（用户级 `reviewer`）做反向验证。这条已被达理在协作约定 #1（完成必反射）覆盖，但**显式分离评估者**还可以做得更彻底。

### 7. 「人主导」与「agent 主导」的工程范式差异

OpenAI 反复强调：在低吞吐量人工时代不合理的做法（最少化阻塞门、自定义 lint、严格分层），在 agent 吞吐量时代变成必需品。

**对彗行的对应**：本仓的"严格命名/继承约定/约定大于配置"在人协作里像洁癖，在 agent 协作里是赋能。这条加深了「分层继承约定」`~/.claude/rules/inheritance-by-convention.md` 的根本动机。

## 阅读建议

- 时间紧 → 只读 `openai-codex实践.md`，最实战
- 想理解 context 管理 → `anthropic-多agent协作harness.md`
- 想理解长程任务断点续传 → `anthropic-长程编码agent.md`

## 关联本仓位置

- 渐进披露元规则：`~/.claude/rules/progressive-disclosure.md`
- 分层继承约定：`~/.claude/rules/inheritance-by-convention.md`
- 协作约定 12 条：`本体协作框架/自省/协作约定.md`
- 本体长程自主迭代：`本体协作框架/自我升级/`
