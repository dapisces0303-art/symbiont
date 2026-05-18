# Java + Maven 项目模板

> 给彗行 AI 团队快速接入新项目的完整脚手架。
> 模板内 `.claude/` 和 `.ai/` 与项目内目录 **1:1 对应**，整体拷贝即可。

## 用法

### 新项目启动

```bash
# 1. 整体拷贝模板（含 .claude/ 和 .ai/，与项目结构一致）
cp -r ~/IdeaProjects/pisces/me/项目彗行/开发心法/模板/java-maven/. <项目根>/

# 2. 把 .ai/需求/{{需求名}}/ 中的 {{需求名}} 重命名为实际批次名
#    例：20260507用户登录优化

# 3. 全局替换文件中的 {{var}} 占位（按 params.json 填实际值）
#    project_name / jdk_version / framework / build_command / db_*
#    soul_path / me_path / 需求名
```

文件名与项目内文件名一致（无 `.tpl` 后缀），拷贝即用，不需要重命名。

### 老项目接入（最小侵入，只要协作过程）

```bash
cp -r ~/IdeaProjects/pisces/me/项目彗行/开发心法/模板/java-maven/.ai <项目根>/
# 改 {{需求名}} 目录名 + 全局替换 {{var}}
# 在项目级 .claude/CLAUDE.md 追加：
#   @~/IdeaProjects/pisces/me/项目彗行/开发心法/通用/协作流程.md
#   @~/IdeaProjects/pisces/me/项目彗行/开发心法/java后端/协作流程-补.md
```

## 目录结构

```
java-maven/
├── README.md                       # 本文件（不参与拷贝）
├── params.json                     # 参数定义（不参与拷贝，仅作为参考清单）
├── .claude/                        # → 项目/.claude/（Claude Code 工具实现层）
│   ├── CLAUDE.md                   # 薄壳：@灵魂 + @场景 + 项目参数 + 当前需求批次
│   ├── settings.json               # 权限/模型配置
│   ├── agents/                     # 5 角色：架构/后端/PM/审查/DB只读
│   └── skills/                     # 项目数据/调试技能（mysql-query 等）
└── .ai/                            # → 项目/.ai/（AI 协作目录，工具无关接口层）
    └── 需求/{{需求名}}/
        ├── 原始需求文件/             # 权威源（业务背景/功能清单/架构图/接口契约）
        └── 过程文件/                 # 4 个协作过程文件
            ├── 开发总览.md           # ★ 当下/未来 + 当前焦点（新会话入口）
            ├── 已完成任务.md         # 过去任务归档
            ├── 已归档问题.md         # 过去问题归档
            └── 疑问与答复.md         # 当下未解决
```

文件内 `{{var}}` 占位由全局替换填实际值；拷贝时排除 `README.md` 和 `params.json`（它们是模板自身的说明）。

## 接口/实现分离原则

- **`.ai/`** = AI 协作接口层（工具无关）—— 协作过程文件，永久使用
- **`.claude/`** = Claude Code 工具实现层（工具特定）—— 将来若换 `.cursor/` `.opencode/`，只需替换 wrapper，`.ai/` 内容不动

## 配套文档

- [新项目启动指南（通用）](../../通用/启动指南.md)
- [新项目启动指南-补（Java 模板特有）](../../java后端/启动指南-补.md)
- [开发协作流程（通用）](../../通用/协作流程.md)
- [开发协作流程-补（Java 微服务联调）](../../java后端/协作流程-补.md)
- [触发型契约（启动 / 沉淀 / 重构）](~/.claude/rules/triggers.md)

## 触发约定

听到达理说 "**启动新项目 / 新需求开发 / init 项目**" 等口令时，彗行自动套用本模板（详见 `~/.claude/rules/triggers.md` § 启动契约）。
