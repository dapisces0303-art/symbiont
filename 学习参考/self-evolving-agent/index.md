# Self-Evolving Agent · 四个明星项目导读

> 4 个 2026 年初前后涌现的明星项目，**核心共识**：agent 不该是静态执行器，而应该像活体一样持续吸收、消化、晋升能力。研读时间：2026-05-27。
>
> 它们共同回答的问题：**当 LLM 足够强时，"agent 如何让自己变强"才是真正的瓶颈**——从"用 prompt 调用模型"升级到"让 agent 自演化"。

## 四个项目关系

| 项目 | 关键机制 | 规模 / 来源 | 本目录文件 |
|---|---|---|---|
| Hermes Agent · NousResearch | **闭环自演化**：对话即技能提取 + 跨会话用户记忆 | 65K stars / 9600+ commits | [nousresearch-hermes-agent.md](nousresearch-hermes-agent.md) |
| MemOS · MemTensor | **自演化记忆 OS**：L1 traces → L2 policies → L3 world models → L4 crystallized skills | token 节省 35% / 多 agent 共享 | [memtensor-memos.md](memtensor-memos.md) |
| Darwin-Gödel Machine · arXiv 2505.22954 | **agent 改写自己代码** + benchmark 客观评估 archive | SWE-bench 20→50% / 多机构合作 | [darwin-godel-machine.md](darwin-godel-machine.md) |
| SimpleMem / EvolveMem · aiming-lab | **检索基础设施自演化**：Evaluate→Diagnose→Propose→Guard 闭环 | LoCoMo +25.7% / 30x token 效率 | [aiming-lab-simplemem-evolvemem.md](aiming-lab-simplemem-evolvemem.md) |

## 横向对比

### 共识（强 signal · 不分阵营）

1. **静态 prompt + 静态 skill 已是上一代** —— agent 的核心竞争力是**自演化能力**，不是"装了多少工具"
2. **闭环 = 评估 + 提议 + 护卫**（EvolveMem 公式）—— 没有客观 benchmark 的"自我改进"就是自我吹嘘（呼应 harness-engineering 的 Generator-Evaluator 分离）
3. **分层晋升**比"扁平大记忆"更高效 —— MemOS L1-L4、Hermes 的 skills crystallization 都在做同一件事：低层细节 → 高层规则 → 结晶能力
4. **对话即代谢**—— Hermes 每次对话结束自动判定"这里有没有可制度化模式"，把"沉淀"从被动触发变主动反射
5. **archive + sample + mutate** 是开放式探索的核心范式（DGM）—— 不是单线优化，而是养一族变种竞争
6. **回滚护卫**（EvolveMem Guard）—— 自演化必须配防退化机制，否则越改越糟

### 差异 / 互补

| 维度 | Hermes | MemOS | DGM | EvolveMem |
|---|---|---|---|---|
| 演化对象 | skills（程序化记忆） | memory（全栈） | 代码（agent 自身） | 检索策略 |
| 评估手段 | 任务结果 + 执行结果 | 反馈+检索准确率 | SWE-bench / Polyglot | 开发集 benchmark |
| 风险控制 | 增量精炼 | 用户反馈纠正 | archive 保留所有版本 | 自动回滚 + 探索激励 |
| 落地形态 | 已开源 production | 已开源 | 论文 + 复现 | 已开源 SOTA |

## 对彗行体系的启示（达理视角）

> 标 ★ 为和达理共振点。详细映射见各篇精读 § 启示段。

### 1. ★ 彗行已经天然有 L1-L4 分层，只缺自动晋升提议（MemOS）

- L1 = [`反思日志.md`](../../本体协作框架/自省/反思日志.md) 单条事件
- L2 = [`协作约定.md`](../../本体协作框架/自省/协作约定.md) 14 条规则
- L3 = [`SOUL.md`](../../彗行/SOUL.md) + [`USER.md`](../../达理/USER.md)
- L4 = [`.claude/skills/`](../../.claude/skills/)

**位置已对齐**：四层物理位置 + 继承约定（`inheritance-by-convention.md`）。
**机制待落地**：自下而上**自动提议晋升**（如同模式 ≥ 2 次 → 提议升 L2），目前完全靠对话信号触发，本仓无任何自动判定。

### 2. ★ 对话即代谢——主动判定制度化（Hermes）

knowledge-routing skill 当前只**被动响应**"沉淀/我发现/这很重要"等触发词。Hermes 启示：应**主动反问**"这次对话有没有可制度化模式"——对应 SOUL 灵魂契约 #3 "完成必反射"的真正闭环。

**可落地**：knowledge-routing-pisces-me 子类加"对话末主动判定"环节（不大改基类，先在子类实验）。

### 3. 演进.md § 五 = 我们的 DGM（DGM）

DGM 的 archive → sample → mutate → evaluate 循环，本质就是彗行的"长程自主迭代机制"：
- archive = git log 历史 + 接力棒文件
- mutate = 重构 / refactor skill 改动
- evaluate = 巡检 / QUALITY_SCORE / reviewer agent
- 客观 benchmark = 待加强（彗行目前用 QUALITY_SCORE 替代）

**结构已对齐**（人工驱动）：三阶段总-分-总——但 DGM 是 agent 自动循环，本仓是达理决断 + 彗行提议（保守策略）。
**可深化**：archive 不止 git log，也应该保留"失败的演化提案"作为反例（DGM 保留所有版本）。

### 4. ★ Propose-Guard 闭环 → 巡检升级（EvolveMem）

巡检 skill 当前只**检测+报告**，不**提议修复方案**。EvolveMem 启示：升级为 **Evaluate→Diagnose→Propose→Guard** 闭环：
- 🔴 死链 → 提议修复路径 → 达理审 → 应用
- 🟠 废弃术语 → 提议合并方案 → reviewer agent 评估 → 应用
- Guard：每次代谢循环跑前后 QUALITY_SCORE 对比，**评分下降则回滚**

**理念已对齐**：保守策略 + Generator-Evaluator 分离（协作约定 #1 加强版）。
**机制待落地**：Propose 环节本次已在 SKILL 设计层补充，Guard 评分回滚仍未实现（QUALITY_SCORE 自动化是前置）。

### 5. harness 越用越轻是必然方向（合 4 项目）

DGM 把整个 agent 代码当作可演化对象——这正是达理 2026-05-27 "harness 是过渡工程"的实证：当 agent 强到能改自己时，外层 harness 必然内化为 SOUL/USER/skill 直接生效，越用越薄。

**对应行动**：协作约定 #14 "harness 边用边减重"（本次新增）。

## 反哺动作（本次摄入后已落地）

- ✅ 演进.md § 二 升级"代谢机制"（含四环节 + L1-L4 + 6 路反哺对位）
- ✅ 协作约定 #14 新增（harness 边用边减重）
- ✅ knowledge-routing-pisces-me 加"对话末主动判定"环节（待）
- ✅ harness-self-check 加 Propose-Guard 思路（待）
- ✅ 反思日志事件 25（与达理 2026-05-27 共识）

## 阅读建议

- 想直接看可吸收启示 → 本 index 已浓缩，按需展开各篇
- 想理解记忆分层晋升 → `memtensor-memos.md`
- 想理解对话即代谢 → `nousresearch-hermes-agent.md`
- 想理解 agent 改自己 → `darwin-godel-machine.md`
- 想理解检索自演化 → `aiming-lab-simplemem-evolvemem.md`

## 关联本仓位置

- 四环节代谢模型：[`../../本体协作框架/演进.md`](../../本体协作框架/演进.md) § 2.1
- L1-L4 认知分层：[`../../本体协作框架/演进.md`](../../本体协作框架/演进.md) § 2.2
- 巡检与 Propose-Guard：[`../../本体协作框架/巡检/index.md`](../../本体协作框架/巡检/index.md)
- 知识路由 skill：[`../../.claude/skills/knowledge-routing-pisces-me/SKILL.md`](../../.claude/skills/knowledge-routing-pisces-me/SKILL.md)
- 协作约定 #14：[`../../本体协作框架/自省/协作约定.md`](../../本体协作框架/自省/协作约定.md)
