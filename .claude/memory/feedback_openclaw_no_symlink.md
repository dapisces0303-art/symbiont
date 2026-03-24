---
name: openclaw_workspace_no_symlink
description: OpenClaw workspace文件必须用cp复制，不能用符号链接——symlink指向workspace外部会被静默忽略
type: feedback
---

OpenClaw workspace 的 bootstrap 文件（SOUL.md、USER.md 等）必须是真实文件，不能是指向 workspace 外部的符号链接。

**Why:** OpenClaw 静默忽略（silently reject）解析到 workspace 目录外部的 symlink target，不报错、不告警。这导致人格文件看似部署成功但实际未被注入系统提示词，分身完全不知道达理的个人信息。排查耗费大量时间。

**How to apply:** deploy.sh 中同步人格文件到 ~/.openclaw/workspace/ 时，必须使用 `cp` 复制而非 `ln -sf` 符号链接。遇到类似"分身不认识达理信息"的问题时，首先检查 workspace 文件是否为 symlink。

补充发现：
- Bootstrap 文件是每轮对话都注入的，不只是 session 创建时
- OpenClaw 只自动加载 8 个固定文件名：SOUL.md、AGENTS.md、USER.md、TOOLS.md、IDENTITY.md、HEARTBEAT.md、BOOTSTRAP.md、MEMORY.md
- 碰到问题反复搞不定时应该去网上搜索，查看 GitHub Issues 等社区资源
