# Java 后端开发场景

> 沉淀达理 5+ 年 Java 后端实战范式（基于 ygg 低代码平台、Spring Boot、MyBatis-Plus、Maven）。
> 用户画像与会话管理在用户级 `~/.claude/CLAUDE.md`。

## 规则索引

### 协作流程（必读）

- [`dev-process-management.md`](rules/dev-process-management.md) — 开发协作模式：核心原则 / 文件职责分工 / 任务状态流转 / 会话流程 / 知识归属判断 / 微服务联调规范
- [`新项目启动指南.md`](新项目启动指南.md) — 启动新项目/新需求时套用：5 步启动 + 第一次会话 checklist + 老项目最小接入

### 通用规范（行业最佳实践）

- [`coding-standards.md`](rules/coding-standards.md) — 编码规范（含命名、DDD 分层、接口设计、代码风格）
- [`database-design.md`](rules/database-design.md) — 数据库设计
- [`mq-conventions.md`](rules/mq-conventions.md) — MQ 约定

### 达理式后端编程模型（总览 + 详解）

- [`达理式-后端编程模型.md`](rules/达理式-后端编程模型.md) — **总览（必读）**：13 个模型，含 Service 5 步模板 / 接口约定 / 异常 / QueryObject / MQ 解耦 等
- [`达理式-分层实现要点.md`](rules/达理式-分层实现要点.md) — Controller / Service / Biz 三层各自怎么写：编码骨架 + 关键约束 + 反例集 + 实战索引
- [`达理式-命令对象模式.md`](rules/达理式-命令对象模式.md) — CQRS-like：CXxx + ABaseCommand + doAction 编排（含修复类命令的 4 条特殊约束）
- [`达理式-MQ消息编程模型.md`](rules/达理式-MQ消息编程模型.md) — MQ 抽象层：开发者 4 件事 + 框架兜底 + 已知坑 + 新项目实现路径

### 达理式架构范式（5 大引擎从 ygg 提炼）

- [`达理式-Schema驱动.md`](rules/达理式-Schema驱动.md) — 类型字段 + 多态反序列化，让 schema 即接口
- [`达理式-DAG引擎.md`](rules/达理式-DAG引擎.md) — 可视化业务用"节点 + 连线 + 配置"三件套
- [`达理式-节点动作框架.md`](rules/达理式-节点动作框架.md) — 接口 + 模板 + 注册表，承载多类型节点执行
- [`达理式-组件生命周期.md`](rules/达理式-组件生命周期.md) — 业务对象抽 N 个生命周期方法
- [`达理式-状态机异步任务.md`](rules/达理式-状态机异步任务.md) — log + MQ + 状态机 + memoization

## 引用方式

具体项目可在自己的 `CLAUDE.md` 加：

```markdown
@~/IdeaProjects/pisces/me/开发心法/java后端/CLAUDE.md
```

或按需引单个 rule：

```markdown
@~/IdeaProjects/pisces/me/开发心法/java后端/rules/达理式-DAG引擎.md
```

## 持续迭代

发现新范式 / 被达理纠正过的设计 / 重要决策 → 沉淀到本目录。
触发约定见 [`design-mindset.md` § 沉淀契约](../../.claude/rules/design-mindset.md#沉淀契约critical)。
