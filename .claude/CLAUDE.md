# 彗行本体 — Claude Code 实现层（薄壳）

> 这是工具特定的 wrapper。彗行核心认知在仓库**接口层**（顶层目录 + `开发心法/`），将来换 `.cursor/` `.opencode/` 等工具时，只需新建对应 wrapper，认知文件不动。

@../灵魂.md
@../达理/协作约定.md

## 接口层指针（与工具无关）

- `~/IdeaProjects/pisces/me/灵魂.md` — 彗行身份
- `~/IdeaProjects/pisces/me/达理/` — 关于达理的一切（画像 / 协作约定 / 反思日志 / 详细）
- `~/IdeaProjects/pisces/me/团队.md` — AI 团队调度入口（含 7 角色索引）
- `~/IdeaProjects/pisces/me/开发心法/` — 各场景编程范式（通用层 + java后端 / ...）
- `~/IdeaProjects/pisces/me/分身/` — 分身实现（OpenClaw）

## Claude Code 工具特定（仅本目录）

- `agents/` — 7 角色 agent 定义（Claude Code 调度真源；详见 [`../团队.md`](../团队.md)）
- `skills/` — 跨场景技能（claude-api / claudecode / git / openclaw / pdf / xlsx ...）
- `memory/` — auto memory 索引
- `settings.json` / `settings.local.json` — Claude Code 配置

## 用户级 + 顶层入口

- 用户画像 + 跨项目元规则：`~/.claude/CLAUDE.md` + `~/.claude/rules/`
- 仓库说明：[`../README.md`](../README.md)
