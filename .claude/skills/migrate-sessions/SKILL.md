---
name: migrate-sessions
description: 将其他项目的Claude Code会话迁移到当前项目，使其在/resume中可见
disable-model-invocation: true
---

# 迁移会话（migrate-sessions）

将其他项目空间的 Claude Code 历史会话迁移到当前项目，使其在 `/resume` 中可见。

## 原理

Claude Code 的会话记录存储在 `~/.claude/projects/<编码后的项目路径>/` 目录下，每个会话一个 `.jsonl` 文件。`/resume` 命令扫描当前项目对应目录下的 `.jsonl` 文件来列出历史会话。

将 `.jsonl` 文件从源项目目录复制到目标项目目录，即可在目标项目的 `/resume` 中看到这些会话。

## 使用方式

用户会说类似：
- "把 xxx 项目的会话迁移过来"
- "从 /path/to/project 迁移session"
- "migrate sessions from xxx"

## 执行步骤

### 1. 确定源项目路径
向用户确认源项目的完整路径（如 `/Users/xxx/projects/old-project`）

### 2. 编码路径
将路径中的 `/` 替换为 `-`，去掉开头的 `-`。
例：`/Users/dali/projects/old` → `-Users-dali-projects-old`

### 3. 列出源会话
```bash
ls ~/.claude/projects/<编码后的源路径>/*.jsonl
```
展示给用户选择要迁移哪些会话。可以通过读取 .jsonl 文件的前几行来显示会话摘要。

### 4. 确定目标目录
当前项目对应的目录：
```bash
# 当前工作目录编码后
ls ~/.claude/projects/<编码后的当前路径>/
```

### 5. 复制会话文件
```bash
cp ~/.claude/projects/<源>/<session-id>.jsonl ~/.claude/projects/<目标>/
```

### 6. 验证
告知用户迁移完成，可以通过 `/resume` 查看。

## 注意事项
- 这是**复制**操作，不会删除源项目的会话
- 会话内容中引用的文件路径仍指向原项目，不会自动更新
- 如果目标目录不存在，需要先创建：`mkdir -p ~/.claude/projects/<目标>/`
- 会话文件可能较大（几十MB），注意磁盘空间
