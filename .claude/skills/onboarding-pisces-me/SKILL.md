---
name: onboarding-pisces-me
description: onboarding 的彗行特化（继承基类）。补 `.ai/`+`.claude/` 双层结构、彗行经验沉淀场景接入、工程全景沉淀位置、长程自主迭代衔接。任意业务项目内入驻类触发词激活。
---

# 入驻 · 彗行体系特化（L1 子类）

> 继承自基类 [`~/.claude/skills/onboarding/SKILL.md`](../onboarding/SKILL.md)——通用方法论（触发词分流 / 起点判断 / 核心理念 / 5 步动作 / Phase 2 / 沉淀回路）由基类承载，本 skill 只补彗行增量。
> 套用 [`~/.claude/rules/inheritance-by-convention.md`](../../rules/inheritance-by-convention.md) 分层继承约定。

## 触发场景

达理在**任意业务项目**说："启动新项目 / init / 新需求开发 / 新业务接入 / 入驻 / 接手 / 摸下 / 当新员工探索 / 继续入驻"——本 skill 与基类联合触发。

## 彗行增量（认知权威源）

详细本体特化认知见 [`~/IdeaProjects/pisces/me/项目彗行/协作机制/入驻契约.md`](~/IdeaProjects/pisces/me/项目彗行/协作机制/入驻契约.md)（保留作为接口层 / 工具无关认知，本 skill 是 Claude Code 工具层薄壳）。

核心增量：

1. **协作配置 = `.ai/` + `.claude/` 双层结构**：
   - `.ai/`（接口层 · 工具无关 · 达理 + 项目彗行共建）：`项目规范与约定/` / `requirements/` / `工作流程.md` / `toSelf/`
   - `.claude/`（实现层 · Claude Code 工具特定 · 动态生成）：`CLAUDE.md` @ 引用 + `skills/` + `memory/`
   - 详细见 [`~/IdeaProjects/pisces/me/项目彗行/项目上下文/结构与职责.md`](~/IdeaProjects/pisces/me/项目彗行/项目上下文/结构与职责.md) §五动态搭建

2. **场景接入**（基类 §0「场景」的彗行实例化）：识别技术栈后 @ 引用对应 [`~/IdeaProjects/pisces/me/项目彗行/经验沉淀/<场景>/`](~/IdeaProjects/pisces/me/项目彗行/经验沉淀/) 入口（java后端 / 前端 / Python / 跨栈 / 数据库 / 通用 ...）。

3. **首批入口的彗行格式**：`.ai/requirements/<yyyyMMdd_req_xxx>/`，含 `原始需求/`（达理填）+ `index.md`（"当前焦点"）+ `prd.md` / `task.md` / `question.md` / `memory.md`（按需）。

4. **工程全景的彗行存放位置**：`.ai/项目规范与约定/工程全景.md`，子项目深探产出住 `.ai/项目规范与约定/外围工程/<工程>.md` 或 `核心模块/<模块>.md`。

5. **Phase 2 长程自主迭代衔接**：转入 [`~/IdeaProjects/pisces/me/本体协作框架/长程自主迭代.md`](~/IdeaProjects/pisces/me/本体协作框架/长程自主迭代.md) 机制。

6. **沉淀回路的彗行路由**：踩坑/范式 → 走 [`knowledge-routing-pisces-me` skill](../knowledge-routing-pisces-me/SKILL.md)（沉淀契约彗行特化）决定归宿。

## 子类继续扩展

未来若某业务项目需要更特化的入驻规则（如 ygg 项目特有的入驻动作），按约定继续命名 `onboarding-pisces-me-<项目>`，住对应项目的 `.claude/skills/`，本 skill 自动成为 L1 中间层。
