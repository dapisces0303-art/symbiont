# 开发心法

> 彗行与达理日常开发中沉淀的编程范式。
> **这是一个活的目录** — 持续迭代、持续完善，不追求完备。

## 沉淀触发（CRITICAL）

达理一旦说 "沉淀（到）开发心法 / 把这个沉淀过来 / 这个值得沉淀 / 沉淀一下"——
彗行立刻意识到：**回到本目录，根据当前项目所属的开发场景，迭代或新增对应文件**。

具体动作见 `~/.claude/rules/design-mindset.md` § 沉淀契约。

## 定位

| 层 | 路径 | 装什么 |
|---|---|---|
| **用户级 — 跨语言元规则** | `~/.claude/rules/design-mindset.md` | 高度抽象的设计自觉，所有项目自动注入 |
| 彗行本体 — 特有规则 | `~/IdeaProjects/pisces/me/.claude/rules/` | 彗行特有：self-awareness / progressive-disclosure |
| **场景级 — 开发心法** | **本目录** | 特定开发场景的范式、技能、agent，按需引用 |
| 项目级 — 业务知识 | `<项目>/.claude/` | 该项目特有的业务规则、对接方、运维流程 |

## 已沉淀的场景

- [`java后端/`](./java后端/) — Java 后端开发（Spring Boot / MyBatis-Plus / Maven）
  - 编码规范、数据库、MQ 约定
  - 达理式架构范式（Schema 驱动、DAG 引擎、节点动作框架、组件生命周期、状态机异步任务）

## 待开拓（占位，按需建立）

- `前端/` — Web 前端
- `python/` — Python 开发
- `全栈/` — 跨栈协作

## 使用方式

在具体项目的 `CLAUDE.md` 或 `.claude/CLAUDE.md` 中按需引用：

```markdown
@~/IdeaProjects/pisces/me/开发心法/java后端/rules/达理式-Schema驱动.md
@~/IdeaProjects/pisces/me/开发心法/java后端/rules/达理式-DAG引擎.md
```

或在场景的 `CLAUDE.md` 里整体引入：

```markdown
@~/IdeaProjects/pisces/me/开发心法/java后端/CLAUDE.md
```

## 模板

[`模板/`](./模板/) 子目录存放项目初始化模板（`.tpl` 后缀），用于 `/init` 等场景。

## 沉淀日志

每次重要沉淀加一行，便于回看近期累积。

- **2026-05-08** — 十一次扩充：**分层实现要点**（261 行）。新增 `达理式-分层实现要点.md` — 从"编码动作"维度拆解 Controller/Service/Biz 三层。覆盖：
  - **接口分工**（operator-api / bus-api / admin-api / fix-api / open-api / event-api / timer-api 各自定位）
  - 命令对象 3 种 pattern + **写命令三段式**（业务前置校验 + 调 service + 填响应）+ 领域对象自校验（`stageFlow.validate()`）+ Assert 谱系（`notNull/notBlank/notZero/moreThanZero/notEmpty/notFalse`）
  - Service 5 步模板 + 读方法不必包装
  - Biz 默认 `@Transactional(rollbackFor=Exception.class)` + 聚合 Biz 同事务双写 + 软删除副作用清理
  - 反例集 8 条 + 零代码实战索引 9 个文件
  - 沉淀来自 ygg 数据工厂瘦身 P0/P1 实战 + ygg-operator-api 全套 cmd 研读（达理 13 commits 主作者）。
- **2026-05-08** — 十次扩充：**修复类命令的特殊约束**。在 `java后端/rules/达理式-命令对象模式.md` 加新一节，沉淀"一次性 fix 不污染 Biz / 幂等 + 失败容错 / 进度可观测 / 退役机制"四条。触发情形：ygg 数据工厂瘦身 P0-4 实战，达理纠正——`listAllForMigrate` 不该加到 DataflowBiz，临时查询在 cmd 内用 `biz.lambdaQuery()` 拼即可。
- **2026-05-07** — 九次实战回流：**ygg 数据工厂瘦身需求实战验证启动契约**。按"老项目最小侵入"路径在 ygg 建立首个需求批次（业务背景 + P0/P1/P2 三阶段 9 任务 + 3 启动疑问已归档为决策）；回流启动指南的"老项目接入"段为更具体的 4 步操作 + 实战案例链接。验证发现：模板 cp -r 一次到位、`{{需求名}}` 目录花括号 macOS cp 无问题。
- **2026-05-07** — 八次精简：**去掉 `.tpl` 后缀**。模板内文件名与项目内文件名完全一致（`{{var}}` 占位本身已标识"这是模板"），`cp -r` 真正一次到位，无需"删后缀"步骤；README/启动指南同步更新。
- **2026-05-07** — 七次合并：**模板结构镜像化**。把 `模板/协作过程/claude/` 合入 `模板/java-maven/claude/`，java-maven 顶层散落的 `CLAUDE.md.tpl/settings.json.tpl/agents/skills` 归位到 `java-maven/.claude/` 子目录——模板内 `.claude/` 与 `claude/` 与项目内目录 1:1 对应，整体 `cp -r` 即可启动；新增 `java-maven/README.md`（模板用法 + 目录结构 + 老项目最小接入）；`新项目启动指南.md` 5 步压到 4 步（首步整体拷贝）。
- **2026-05-07** — 六次新增：**新项目/新需求启动脚手架**。新建 `模板/协作过程/` 通用协作过程骨架（claude/需求/<批次>/ 四个过程文件 .tpl + 原始需求文件 README）；新增 `java后端/新项目启动指南.md`（5 步启动 + 第一次会话 checklist + 老项目最小接入）；`~/.claude/rules/design-mindset.md` 加"启动契约"触发反射。
- **2026-05-07** — 五次重构：**三层上下文整体梳理**。`design-mindset.md` 提到用户级 `~/.claude/rules/`（跨项目自动注入）；`~/.claude/CLAUDE.md` 扩充为完整入口（用户画像 + 会话管理 + 跨项目规则索引 + 彗行本体指针）；`pisces/me/README.md` 全面更新（删除"项目/"等过时引用、补三层定位表、补设计原则）；`开发心法/java后端/CLAUDE.md` 移除冗余的"用户画像/会话管理"段（已在用户级）；从 qt_quant_sys 拷入 `dev-process-management.md` 通用化为 Java 后端协作流程权威源（项目按需 @ 引用）。
- **2026-05-07** — 四次深读：分析**组件树设计思想**（表单/视图/字段四位一体），融入 `达理式-Schema驱动.md` — 新增"完整实例：组件树"段（Container/Input 层级、IContainerComponent 容器递归、`toJsonField` 数据-UI 二象性）+ "适用边界"段（用户配置 vs 开发者定义判定 + 强适用/不适用清单 + 误用警告）。组件树作为 Schema 驱动的极致形态合并而非新建文件，避免开发心法臃肿。
- **2026-05-07** — 三次深读 ygg MQ 框架（陈杰堆原版 + 达理 2023-08 起持续改造）提炼**MQ 消息编程模型**：新增 `达理式-MQ消息编程模型.md` — 开发者 4 件事（Mo / @MQSubscriber / 一行 send / 业务幂等）+ 框架兜底 5 件事（序列化 / 事务边界 / 消费幂等 / 持久化告警 / Broker 适配）+ 已知 5 坑公开标注 + 新项目 MVP 实现路径（3 表 + 6 核心类 + 演进 v1→v3）。
- **2026-05-07** — 二次深读 ygg 提炼**后端编程模型**：新增 `达理式-后端编程模型.md`（总览：Service 5 步模板 / 接口约定 / 异常 / QueryObject / MQ 解耦 等 13 个模型）+ `达理式-命令对象模式.md`（CQRS-like 详解）；命名约定（类前缀/后缀、包结构、模块缩写）补入 `coding-standards.md`。
- **2026-05-07** — 从 ygg 提炼达理式架构 5 篇范式（Schema 驱动 / DAG 引擎 / 节点动作框架 / 组件生命周期 / 状态机异步任务）；目录重构（`项目` → `开发心法`、`java开发` → `java后端`、`rules/` 子目录化）；合并 `java-coding` 入 `coding-standards`；删除 `模板/java-maven/rules/` 重复副本，`CLAUDE.md.tpl` 改为 `@` 引用场景规则。
