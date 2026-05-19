---
name: init-project
description: 初始化项目的星轨工程体系配置。当需要为新项目或已有项目搭建 .claude/ 和 .ai/ 目录结构时使用。
---

# 初始化「星轨」工程体系

为目标项目创建完整的 Claude Code 配置和协作过程目录结构。

## 输入
- **项目路径**：目标项目的绝对路径
- **模板类型**：使用哪个模板（默认 java-maven）
- **参数值**：根据 params.json 提供的参数

## 执行步骤

### 1. 读取模板参数定义
读取 `me/项目彗行/开发心法/模板/{模板类型}/params.json`，列出所有参数及默认值。
向达理确认缺少默认值的必填参数。

### 2. 创建 .claude/ 配置目录
在项目根目录创建：
```
{project}/.claude/
├── CLAUDE.md          ← 从模板 CLAUDE.md 实例化
├── settings.json      ← 从模板 settings.json 实例化
├── skills/            ← 从 skills/ 复制
├── rules/             ← 直接复制（不需要参数化的规则）
├── agent-memory/      ← 空目录，agent运行时自动填充
└── memory/
    └── MEMORY.md      ← 空索引
```

### 3. 创建 .ai/ 协作过程目录
根据当前需求批次创建：
```
{project}/.ai/
├── index.md
├── 工作流程.md
├── 项目规范与约定/
├── requirements/
│   ├── index.md              ← 项目需求状态总览
│   ├── task.md               ← 多需求任务汇总（上层看板）
│   ├── question.md           ← 多需求疑问汇总（上层看板）
│   ├── memory.md             ← 跨需求记忆
│   └── <yyyyMMdd_req_xxx>/
│       ├── index.md          ← 需求主入口＝总览
│       ├── prd.md            ← 产品需求拆解
│       ├── task.md           ← 任务看板
│       ├── question.md       ← 未解决疑问
│       ├── memory.md         ← 需求记忆
│       ├── 原始需求/          ← 达理维护·权威源
│       └── 技术输出/          ← SQL / 技术方案
└── toSelf/
    ├── 已阅/
    └── 已阅并沉淀/
```

### 4. 更新 .gitignore
确保 `.claude/` 和 `.ai/` 被排除在 git 之外。

### 5. 参数替换
遍历所有模板文件，将 `{{参数名}}` 替换为实际值。

### 6. 验证
- 确认所有模板文件已实例化
- 确认目录结构完整
- 输出初始化摘要

## 模板位置
`/Users/dalihuang/IdeaProjects/pisces/me/项目彗行/开发心法/模板/`
