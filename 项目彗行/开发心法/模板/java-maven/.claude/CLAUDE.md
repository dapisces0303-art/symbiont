# {{project_name}} — Claude Code 实现层（薄壳）

> 灵魂 / 画像 / 协作约定由用户级 `~/.claude/CLAUDE.md` 全局注入，本薄壳不重复 @。

@{{me_path}}/项目彗行/开发心法/java后端/CLAUDE.md

## 项目参数

- **JDK**：{{jdk_version}}
- **构建**：Maven 3.8.5
- **框架**：{{framework}}
- **数据库**：{{db_type}}（host: {{db_host}}, port: {{db_port}}, name: {{db_name}}, user: {{db_user}}）
- **构建命令**：`{{build_command}}`

## 当前需求批次

**路径**：`.ai/requirements/{{需求名}}/`
**入口**：`.ai/requirements/{{需求名}}/index.md` § 当前焦点

## 协作流程

@{{me_path}}/项目彗行/开发心法/初始化指南.md
@{{me_path}}/项目彗行/开发心法/java后端/协作流程-补.md

## AI 团队 agent

agent 调度走**本体**（7 角色真源 `~/IdeaProjects/pisces/me/.claude/agents/`）。
推荐模式 A：`cd ~/IdeaProjects/pisces/me/ && claude`，彗行调度团队在本项目干活。
驻场模式 B（本项目内直接 `claude`）如需项目内 subagent，再按需从本体 `.claude/agents/` cp。

## 初始化

- 搜索是否有合适的插件或技能可以接入此项目
