---
name: git
description: "Git 操作通用技能。涵盖提交规范、push策略、分支管理等。执行 git commit、git push 或任何 git 操作时自动触发。配置参数见 config.json。"
user-invocable: true
allowed-tools: Bash(git:*), Read
---

# Git 操作技能

## 触发条件
当涉及以下操作时触发：git commit、git push、git 分支管理、代码提交、版本管理

## 配置加载
执行 git 操作前，**必须先读取 config.json**，根据配置决定行为。

## 提交流程

### 1. 读取配置
```
读取 .claude/skills/git/config.json → 获取当前仓库的行为参数
```

### 2. Commit message 规范

格式由 `commit.format` 定义，默认：
```
<type>: <subject>
```

#### type 类别
| type | 说明 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修复 bug |
| `refactor` | 重构（非新功能，非修复 bug） |
| `test` | 增加测试 |
| `docs` | 文档变更 |
| `chore` | 配置、依赖、辅助工具变动 |

#### subject 规则
- 简短描述 commit 目的
- 不超过 `commit.max_subject_length` 个字符（默认 50）
- 结尾不加句号

### 3. 提交后行为
- `auto_push = true` → commit 成功后自动 `git push <remote> <branch>`
- `auto_push = false` → 仅 commit，不 push
- `co_author = true` → 自动追加 `Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>`

### 4. 示例
```
feat: 添加ai润色功能
fix: 修复并发执行覆盖数据的问题
refactor: 移除废弃功能代码
docs: 补充同步机制说明
chore: 更新 gitignore 和部署脚本
```
