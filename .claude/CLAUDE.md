# 彗行本体 — Claude Code 实现层（薄壳）

> 这是工具特定的 wrapper。彗行核心认知在仓库**接口层**（顶层各支柱目录），将来换 `.cursor/` `.opencode/` 等工具时，只需新建对应 wrapper，认知文件不动。
>
> 灵魂 / 画像 / 协作约定由**用户级** `~/.claude/CLAUDE.md` 全局 @ 注入（所有项目生效），本体级不再重复 @（去重）。

## 接口层指针（与工具无关）

- `~/IdeaProjects/pisces/me/彗行/` — 彗行身份·不变内核（锻造出口 = `SOUL.md`）
- `~/IdeaProjects/pisces/me/达理/` — 用户画像 `USER.md` / 事实细节（自传 / 现状 / 性格 / 健康 …扁平子文件）
- `~/IdeaProjects/pisces/me/本体协作框架/` — 彗行自我管理（认知达理 / 自觉性 / 自省自我沉淀 / 重构 / 自我升级 / 名词解释 / 框架约定）
- `~/IdeaProjects/pisces/me/项目彗行/` — 本体在业务项目里的化身（项目上下文 + 协作机制）
- `~/IdeaProjects/pisces/me/彗行的AI 团队/` — AI 团队（含 7 角色索引；真源在本目录 `agents/`）
- `~/IdeaProjects/pisces/me/分身彗行/` — 分身实现（OpenClaw）

## 触发型契约（本体专属）

触发型契约由 Claude Code skill 系统承载（按需触发，不污染常驻 context）。本体子类 skill：
- `refactor-pisces-me` — 重构契约本体特化（继承用户级 `refactor`，套 [`~/.claude/rules/inheritance-by-convention.md`](~/.claude/rules/inheritance-by-convention.md) 分层继承约定）

认知层（工具无关）住 [`../本体协作框架/重构/index.md`](../本体协作框架/重构/index.md)。

## Claude Code 工具特定（仅本目录）

- `agents/` — 7 角色 agent 定义（Claude Code 调度真源；接口在 [`../彗行的AI 团队/团队.md`](../彗行的AI 团队/团队.md)）
- `skills/` — 跨场景技能（claudecode / openclaw / server-proxy / refactor-pisces-me 本体子类 ...）
- `memory/` — Claude Code 跨会话自动加载层。**仅放实现层快照**（如 `user_profile.md`）；权威源在体系层（SOUL / USER / 协作约定 / 沉淀契约），不在 memory 重复
- `settings.json` / `settings.local.json` — Claude Code 配置

## 用户级 + 顶层入口

- 用户级游离件全图：见 [`../本体协作框架/对外接口.md` §四 外部托管文件](../本体协作框架/对外接口.md)（用户级 CLAUDE.md / rules/ / settings.json / skills/ 等仓外但归本体管理的文件）
- 仓库说明：[`../README.md`](../README.md)
