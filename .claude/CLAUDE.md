# 彗行本体 — Claude Code 实现层（薄壳）

> 这是工具特定的 wrapper。彗行核心认知在仓库**接口层**（顶层各支柱目录），将来换 `.cursor/` `.opencode/` 等工具时，只需新建对应 wrapper，认知文件不动。

@../彗行/SOUL.md
@../达理/协作约定.md

## 接口层指针（与工具无关）

- `~/IdeaProjects/pisces/me/彗行/` — 彗行身份·不变内核（锻造出口 = `SOUL.md`）
- `~/IdeaProjects/pisces/me/达理/` — 用户画像 `USER.md` / 协作约定 / 反思日志 / 事实细节（扁平子文件）
- `~/IdeaProjects/pisces/me/本体协作框架/` — 彗行自我管理（认知达理 / 自觉性 / 自省自我沉淀 / 重构 / 自我升级 / 名词解释 / 框架约定）
- `~/IdeaProjects/pisces/me/项目彗行/` — 本体在业务项目里的化身（开发心法 + 项目协作框架）
- `~/IdeaProjects/pisces/me/彗行的AI 团队/` — AI 团队（含 7 角色索引；真源在本目录 `agents/`）
- `~/IdeaProjects/pisces/me/分身彗行/` — 分身实现（OpenClaw）

## Claude Code 工具特定（仅本目录）

- `agents/` — 7 角色 agent 定义（Claude Code 调度真源；接口在 [`../彗行的AI 团队/团队.md`](../彗行的AI 团队/团队.md)）
- `skills/` — 跨场景技能（claude-api / claudecode / git / openclaw / pdf / xlsx ...）
- `memory/` — auto memory 索引
- `settings.json` / `settings.local.json` — Claude Code 配置

## 用户级 + 顶层入口

- 用户画像 + 跨项目元规则：`~/.claude/CLAUDE.md` + `~/.claude/rules/`
- 仓库说明：[`../README.md`](../README.md)

## 渐进披露约定（对用户级渐进披露的扩展说明）
### 除外文件
- `彗行/SOUL.md`, 这里SOUL.md实际上充当index.md的作用，只是为了跟世界标准规范对齐，使用SOUL.md, 这样在定义分身彗行时，可以很直接引用SOUL.md，这是跟外界规范命名体系一致带来的好处
- `达理/USER.md`, 跟上面SOUL.MD是一样的道理
