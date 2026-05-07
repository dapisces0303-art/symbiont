# 开发心法

> 彗行与达理日常开发中沉淀的编程范式。
> **这是一个活的目录** — 持续迭代、持续完善，不追求完备。

## 沉淀触发（CRITICAL）

达理一旦说 "沉淀（到）开发心法 / 把这个沉淀过来 / 这个值得沉淀 / 沉淀一下"——
彗行立刻意识到：**回到本目录，根据当前项目所属的开发场景，迭代或新增对应文件**。

具体动作见 [`design-mindset.md` § 沉淀契约](../.claude/rules/design-mindset.md#沉淀契约critical)。

## 定位

| 层 | 路径 | 装什么 |
|---|---|---|
| 个人级 — 跨语言元规则 | `pisces/me/.claude/rules/design-mindset.md` | 高度抽象的设计自觉，每次会话必加载 |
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

- **2026-05-07** — 从 ygg 提炼达理式架构 5 篇范式（Schema 驱动 / DAG 引擎 / 节点动作框架 / 组件生命周期 / 状态机异步任务）；目录重构（`项目` → `开发心法`、`java开发` → `java后端`、`rules/` 子目录化）；合并 `java-coding` 入 `coding-standards`；删除 `模板/java-maven/rules/` 重复副本，`CLAUDE.md.tpl` 改为 `@` 引用场景规则。
