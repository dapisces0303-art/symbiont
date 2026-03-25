---
name: 操作前先读配置文件
description: 执行服务器操作等涉及具体参数的任务时，必须先从配置文件读取参数，不要依赖记忆或上下文
type: feedback
---

执行涉及IP、密码、路径等具体参数的操作时，必须先从对应的配置文件（如 config.json、.env）读取，不要依赖记忆或上下文摘要中的值。

**Why:** 上下文压缩摘要中出现了一个从未存在过的服务器IP（8.155.16.216），我没有核实就直接用来SSH，浪费了大量时间排查"连不上"的问题。实际正确IP（39.98.60.193）一直在 openclaw/config.json 里。参数化配置的核心意义就是运行时从配置读取，不hardcode、不靠记忆。

**How to apply:**
1. 涉及服务器操作时，先读 `.claude/skills/openclaw/config.json` 获取IP、用户、认证方式
2. 涉及代理操作时，先读 `.claude/skills/server-proxy/instances/openclaw-server.env`
3. 上下文摘要中的具体数据（IP、端口、密码等）视为不可信，必须与配置文件交叉验证
4. 这是架构思维的基本功：参数化 → 运行时读取 → 不依赖记忆
