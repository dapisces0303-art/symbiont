---
name: init-project
description: 初始化项目的星轨工程体系配置。当需要为新项目或已有项目搭建 .claude/ 和 claude/ 目录结构时使用。
---

# 初始化「星轨」工程体系

为目标项目创建完整的 Claude Code 配置和过程文件结构。

## 输入
- **项目路径**：目标项目的绝对路径
- **模板类型**：使用哪个模板（默认 java-maven）
- **参数值**：根据 params.json 提供的参数

## 执行步骤

### 1. 读取模板参数定义
读取 `me/项目/模板/{模板类型}/params.json`，列出所有参数及默认值。
向达理确认缺少默认值的必填参数。

### 2. 创建 .claude/ 配置目录
在项目根目录创建：
```
{project}/.claude/
├── CLAUDE.md          ← 从 CLAUDE.md.tpl 实例化
├── settings.json      ← 从 settings.json.tpl 实例化
├── agents/            ← 从 agents/*.tpl 实例化
├── skills/            ← 从 skills/*.tpl 实例化
├── rules/             ← 直接复制（不需要参数化的规则）
├── agent-memory/      ← 空目录，agent运行时自动填充
└── memory/
    └── MEMORY.md      ← 空索引
```

### 3. 创建 claude/ 过程文件目录
根据当前需求批次创建：
```
{project}/claude/
└── {yyyyMMdd}{需求名}/
    ├── 原始需求文件/
    └── 过程文件/
        ├── 疑问与答复.md
        ├── 已归档问题.md
        └── (其他文件按需创建)
```

### 4. 更新 .gitignore
确保 `.claude/` 和 `claude/` 被排除在 git 之外。

### 5. 参数替换
遍历所有 .tpl 文件，将 `{{参数名}}` 替换为实际值，输出去掉 .tpl 后缀。

### 6. 验证
- 确认所有 .tpl 文件已实例化
- 确认目录结构完整
- 输出初始化摘要

## 模板位置
`/Users/dalihuang/IdeaProjects/pisces/me/项目/模板/`
