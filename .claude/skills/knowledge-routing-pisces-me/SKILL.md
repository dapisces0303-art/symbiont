---
name: knowledge-routing-pisces-me
description: knowledge-routing 的彗行特化（继承基类）。补 8 行全景路由表（用户级 rules/经验沉淀/反思日志/协作约定/SOUL+USER/本体协作框架 等具体位置）+ toSelf 反哺通道。任意项目内学习信号触发。
---

# 知识路由 · 彗行体系特化（L1 子类）

> 继承自基类 [`~/.claude/skills/knowledge-routing/SKILL.md`](../knowledge-routing/SKILL.md)——三类触发信号 / 路由原则 / 动作流程 / 防散落 由基类承载，本 skill 只补彗行增量。
> 套用 [`~/.claude/rules/inheritance-by-convention.md`](../../rules/inheritance-by-convention.md) 分层继承约定。

## 触发场景

达理在**任意项目**说："沉淀 / 我发现 / 别再 / 不要 / 以后都要 / 这很重要 / 记住"等学习信号——本 skill 与基类联合触发。

## 彗行增量（认知权威源）

详细认知见 [`~/IdeaProjects/pisces/me/项目彗行/协作机制/沉淀契约.md`](~/IdeaProjects/pisces/me/项目彗行/协作机制/沉淀契约.md)（接口层 / 工具无关认知，本 skill 是工具层薄壳）。

## 彗行 8 行全景路由表

按"沉淀对象"决定归属（基类「路由原则」在彗行的精确实例化）：

| 沉淀对象 | 去向（权威源） | 触发举例 |
|---|---|---|
| 跨工具中性元规则 | `~/.claude/rules/` 新增独立文件 | "渐进披露 / 分层继承约定 这种跨工具元规则" |
| 跨场景方法论 | `~/.claude/skills/<base>/SKILL.md` 新建基类 | "入驻 / 重构 / 沉淀 这种通用方法论" |
| 跨语言后端编程心法 | `~/IdeaProjects/pisces/me/项目彗行/经验沉淀/java后端/达理式/` | "组件生命周期 / DAG 三件套 / 命令模式 等达理式范式" |
| 对达理认知 / 协作方式（事件层） | `~/IdeaProjects/pisces/me/本体协作框架/自省/反思日志.md` | 被纠正的事件原案 |
| 对达理认知 / 协作方式（规则层） | `~/IdeaProjects/pisces/me/本体协作框架/自省/协作约定.md` | 从事件抽出的可执行规则 |
| 内核级灵魂沉淀 | `~/IdeaProjects/pisces/me/彗行/SOUL.md` / `~/IdeaProjects/pisces/me/达理/USER.md` | 体系底层价值观 / 主人画像 |
| 彗行特有其他认知 | `~/IdeaProjects/pisces/me/本体协作框架/` 对应子目录 | 名词解释 / 演进 / 接口实现分离 等 |
| 特定栈范式 / 踩坑 | `~/IdeaProjects/pisces/me/项目彗行/经验沉淀/<场景>/` | "Java 后端常见踩坑" |
| 项目独有业务规则 | `<项目>/.claude/` 或 `<项目>/.ai/项目规范与约定/` | "这个项目专用的字段约定" |

> **注意**：彗行特有认知的真权威源在 [`本体协作框架/`](~/IdeaProjects/pisces/me/本体协作框架/)（接口层），**不是** `~/IdeaProjects/pisces/me/.claude/`（Claude Code 工具特定薄壳）。

## 彗行特有：沉淀回流（toSelf/）

业务项目 `.ai/toSelf/` 三态目录（未读 / 已阅 / 已阅并沉淀）→ 反哺彗行本体。详见 [`~/IdeaProjects/pisces/me/项目彗行/协作机制/沉淀回流.md`](~/IdeaProjects/pisces/me/项目彗行/协作机制/沉淀回流.md)。

## 彗行特有：自省闭环

反思日志（事件层）↔ 协作约定（规则层）双件套闭环——见 [`~/IdeaProjects/pisces/me/本体协作框架/自省/index.md`](~/IdeaProjects/pisces/me/本体协作框架/自省/index.md)。

## 彗行特有：对话末主动反问的判定门槛

> 基类 §一「主动反问」已确立"任务后自检值得沉淀吗"的原则，本节补彗行的**具体判定门槛**——避免变成噪音。
> 内化来源：[Hermes Agent](~/IdeaProjects/pisces/me/学习参考/self-evolving-agent/nousresearch-hermes-agent.md) 的"对话即代谢"机制。
> **状态：子类实验中** — 下面 5 信号本质是跨工具通用方法论（无彗行专属概念）。先在子类实验 1-2 个月，证明门槛设置合理（不噪音、不漏沉淀）后**上移到基类 [`~/.claude/skills/knowledge-routing/SKILL.md`](../knowledge-routing/SKILL.md) §一"主动反问"行**，子类只保留"5 信号与 L1-L4 晋升的彗行映射"。这是反 [反模式 #1「子类承载本该住基类的内容」](~/.claude/rules/inheritance-by-convention-reference.md) 的暂态。

任务收尾前自检以下信号（**任一命中即触发路由**，无信号则静默结束）：

| 信号 | 含义 | 倾向归属 |
|---|---|---|
| 被达理纠正过 ≥ 1 次 | 行为偏差需规则化 | 反思日志（L1）→ 后续抽到协作约定（L2） |
| 同模式踩坑 ≥ 2 次（本次或历史出现过） | 该结晶为规则 | 协作约定 / 经验沉淀（L2） |
| 抽出了一个可复用方法论 / 命名约定 | 跨场景可复用 | rules/ 或 skill 基类（L4） |
| 对达理画像有新认识 | 主体世界模型迭代 | USER.md（L3） |
| 跨场景验证了某个机制有效 | 成功案例（与失败教训同重） | 经验沉淀 / 协作约定 |

**保守门槛**（避免噪音）：
- 不命中以上 5 项 → 静默
- 命中但内容已与既有规则/认知重复 → 静默
- 命中且属增量 → 立即按 8 行全景路由表写入

**与 L1-L4 晋升提议的关系**：本环节是 L1（traces）层的自动入档；L1 → L2 → L3 → L4 的晋升详见 [`~/IdeaProjects/pisces/me/本体协作框架/演进.md`](~/IdeaProjects/pisces/me/本体协作框架/演进.md) § 2.2。

## 彗行特有：代谢轨迹 + 设计哲学认知

- **代谢轨迹**走 `git log`（commit message 是世界标准的轨迹真源 · 沉淀日志.md 于 2026-05-27 废弃）
- **设计哲学/方法论沉淀** → [`~/IdeaProjects/pisces/me/项目彗行/经验沉淀/认知集.md`](~/IdeaProjects/pisces/me/项目彗行/经验沉淀/认知集.md)（按主题归类 · 不按日期 · 每条 = 核心命题 + Why + 适用场景）

## 子类继续扩展

未来若某业务项目需要更特化的路由规则（如 ygg 项目特有的沉淀去向），按约定继续命名 `knowledge-routing-pisces-me-<项目>`，住对应项目的 `.claude/skills/`，本 skill 自动成为 L1 中间层。
