# OpenClaw 最佳实践全览

> 基于 docs.openclaw.ai 官方文档深度研究，2026-03-22

---

## 一、Token/成本优化（最重要）

### 1.1 问题分析

每次对话消耗 56000+ input tokens 的来源：
- 系统提示（AGENTS.md + SOUL.md + USER.md + MEMORY.md + 当日/昨日记忆）
- 工具定义（默认 `full` profile 加载所有工具）
- 技能提示（所有已加载 skills 的 SKILL.md 内容）
- 会话历史

### 1.2 工具 Profile（最直接有效的手段）

通过 `tools.profile` 控制加载哪些工具，**每个未加载的工具都节省其定义的 token**：

| Profile | 包含工具 | 适用场景 |
|---------|---------|---------|
| `full` | 所有工具（默认） | 开发/全功能 |
| `coding` | 文件I/O、运行时、会话、内存、图像 | 编程任务 |
| `messaging` | 消息和会话管理 | 纯聊天/消息转发 |
| `minimal` | 仅 `session_status` | 最省 token 的模式 |

**配置示例**（在 openclaw.json 中）：
```json5
{
  "tools": {
    "profile": "messaging",  // 日常对话用这个
    "deny": ["browser", "image_generate"],  // 额外排除不需要的
  }
}
```

**按提供商差异化**：
```json5
{
  "tools": {
    "profile": "coding",
    "byProvider": {
      "anthropic/claude-3-haiku": { "profile": "minimal" }  // Haiku 用最小 profile
    }
  }
}
```

**工具组快捷方式**（用 `group:*` 批量控制）：
- `group:fs` — 文件操作（read/write/edit/apply_patch）
- `group:runtime` — 执行和进程（exec/process）
- `group:web` — 网络（web_search/web_fetch）
- `group:ui` — 浏览器和画布
- `group:sessions` — 会话管理
- `group:automation` — cron/hooks 等自动化

### 1.3 Bootstrap 文件大小限制

控制注入上下文的文件体量：
```json5
{
  "agents": {
    "defaults": {
      "bootstrapMaxChars": 20000,      // 单个文件上限（默认 20,000 字符）
      "bootstrapTotalMaxChars": 150000  // 全部文件总上限（默认 150,000 字符）
    }
  }
}
```

**优化建议**：
- 降低 `bootstrapMaxChars` 到 5000-10000，强制精简
- 降低 `bootstrapTotalMaxChars` 到 30000-50000
- 保持 AGENTS.md、SOUL.md、USER.md 尽可能精炼
- 空白文件会被跳过，不浪费 token

### 1.4 Compaction（上下文压缩）

当对话历史过长时自动或手动压缩：

**自动压缩**：上下文接近模型窗口时自动触发，输出标志 `Auto-compaction complete`

**手动压缩**：`/compact [可选指令]`
- 示例：`/compact 只保留决策和待办事项`

**压缩模型配置**（用便宜模型做压缩）：
```json5
{
  "agents": {
    "defaults": {
      "compaction": {
        "model": "openrouter/anthropic/claude-3-haiku",  // 用便宜模型压缩
        "identifierPolicy": "strict"  // 保留标识符
      }
    }
  }
}
```

**Memory Flush 机制**：压缩前自动触发，提醒模型把重要信息保存到 memory 文件，防止信息丢失：
```json5
{
  "agents": {
    "defaults": {
      "compaction": {
        "memoryFlush": {
          "softThreshold": 4000  // 距离上下文上限 4000 token 时触发
        }
      }
    }
  }
}
```

### 1.5 Session Pruning（会话修剪）

在每次 LLM 调用前，从内存中移除旧的工具结果（不影响磁盘记录）：

```json5
{
  "session": {
    "pruning": {
      "mode": "cache-ttl",
      "ttl": 300,                   // 5 分钟 TTL
      "keepLastAssistants": 3,       // 保护最近 3 条助手消息
      "softTrim": { "maxChars": 4000 }  // 大工具结果裁剪到 4000 字符
    }
  }
}
```

**修剪策略**：
- **软修剪**：保留工具结果的开头和结尾，中间用省略号替代
- **硬清除**：用占位符完全替换整个工具结果
- 用户和助手消息永远不被修改
- 包含图像的工具结果被跳过

**成本优势**：减少 cacheWrite 大小，后续请求可复用新缓存

### 1.6 Session Isolation 对 Token 的影响

`session.dmScope` 选项：
- `main`（默认）— 所有 DM 共用一个会话，历史最长，token 消耗最大
- `per-peer` — 每个对话者独立会话
- `per-channel-peer` — 按渠道+对话者隔离

**建议**：使用 `per-channel-peer`，避免不相关的对话历史累积

### 1.7 图像 Token 优化

```json5
{
  "agents": {
    "defaults": {
      "imageMaxDimensionPx": 1200  // 默认值，降低可减少图像 token
    }
  }
}
```

### 1.8 模型选择策略（成本分级）

```json5
{
  "agents": {
    "defaults": {
      "model": {
        "primary": "anthropic/claude-opus-4-6",       // 复杂任务用最强模型
        "fallbacks": [
          "anthropic/claude-sonnet-4-6",              // 降级方案
          "openrouter/anthropic/claude-3-haiku"        // 最便宜的兜底
        ]
      }
    }
  }
}
```

### 1.9 综合优化方案（针对我们的场景）

**日常聊天场景（目标：< 10000 input tokens）**：
```json5
{
  "tools": { "profile": "messaging" },
  "agents": {
    "defaults": {
      "model": "openrouter/anthropic/claude-3-haiku",
      "bootstrapMaxChars": 5000,
      "bootstrapTotalMaxChars": 30000,
      "compaction": {
        "model": "openrouter/anthropic/claude-3-haiku"
      }
    }
  },
  "session": {
    "dmScope": "per-channel-peer",
    "pruning": { "mode": "cache-ttl", "ttl": 300 }
  }
}
```

**深度任务场景**：
```json5
{
  "tools": { "profile": "coding" },
  "agents": {
    "defaults": {
      "model": {
        "primary": "anthropic/claude-sonnet-4-6",
        "fallbacks": ["openrouter/anthropic/claude-3-haiku"]
      }
    }
  }
}
```

---

## 二、Memory 系统最佳实践

### 2.1 目录结构

```
workspace/
  MEMORY.md              # 长期记忆（决策、偏好、事实）— 仅私有会话加载
  memory/
    2026-03-22.md         # 每日日志（仅追加）
    2026-03-21.md         # 会话启动时读取今日+昨日
    ...
```

### 2.2 记忆原则

- "文件是唯一真相来源；模型只'记得'写入磁盘的内容"
- 持久性内容（决策、偏好、约束）写入 `MEMORY.md`
- 运行时上下文写入 `memory/YYYY-MM-DD.md`
- "如果有人说'记住这个'，就写下来（不要只放在 RAM 里）"
- 不在记忆文件中存储秘密（除非明确要求）

### 2.3 Memory Search（语义检索）

配置在 `agents.defaults.memorySearch`：

**嵌入提供商**（自动选择顺序：local > openai > gemini > voyage > mistral）：
```json5
{
  "agents": {
    "defaults": {
      "memorySearch": {
        "enabled": true,
        "provider": "local",           // 本地嵌入（免费，~0.6GB）
        "model": "hf:ggml-org/embeddings-gecko-300m-qat-q8_0",
        "fallback": "openai",          // 本地失败时回退
        "query": {
          "hybrid": {
            "enabled": true,
            "vectorWeight": 0.7,        // 向量权重
            "textWeight": 0.3           // 关键词权重
          }
        }
      }
    }
  }
}
```

**工具**：
- `memory_search` — 语义检索（跨索引片段，~700 字符上限）
- `memory_get` — 精确读取指定文件/行范围

### 2.4 跨目录索引

```json5
{
  "agents": {
    "defaults": {
      "memorySearch": {
        "extraPaths": ["../team-docs", "/srv/shared-notes/overview.md"]
      }
    }
  }
}
```

### 2.5 会话间共享

- `MEMORY.md` 仅在主私有会话加载，不在群组场景使用
- 每日日志文件是共享的（磁盘文件）
- 不同 agent 不共享记忆（workspace 隔离）

---

## 三、Agent 配置最佳实践

### 3.1 工作区关键文件

| 文件 | 作用 | 加载时机 |
|------|------|---------|
| `AGENTS.md` | 操作指令、行为规则 | 每次会话启动 |
| `SOUL.md` | 人格、语气、边界 | 每次会话启动 |
| `USER.md` | 用户上下文、沟通偏好 | 每次会话启动 |
| `IDENTITY.md` | 名称、角色、emoji | bootstrap 时创建 |
| `TOOLS.md` | 本地工具指导（信息性） | 会话启动 |
| `HEARTBEAT.md` | 心跳检查清单 | 可选 |
| `BOOT.md` | 启动指令 | 可选 |

### 3.2 多 Agent 配置

```json5
{
  "agents": {
    "list": [
      { "id": "home", "workspace": "~/.openclaw/workspace-home" },
      { "id": "work", "workspace": "~/.openclaw/workspace-work" }
    ]
  },
  "bindings": [
    { "agentId": "home", "match": { "channel": "whatsapp", "accountId": "personal" }},
    { "agentId": "work", "match": { "channel": "telegram" }}
  ]
}
```

**关键限制**：不应在 agents 间重用 `agentDir`，会导致认证和会话冲突。

### 3.3 Per-Agent 工具控制

```json5
{
  "agents": {
    "list": [{
      "id": "chat-only",
      "sandbox": { "mode": "all", "scope": "agent" },
      "tools": { "allow": ["read"], "deny": ["exec", "write"] }
    }]
  }
}
```

### 3.4 Agent 间协作

默认禁用，需显式启用：
```json5
{
  "tools": {
    "agentToAgent": {
      "enabled": false,
      "allow": ["agent1", "agent2"]
    }
  }
}
```

### 3.5 子代理（Sub-Agents）

```json5
{
  "subagents": {
    "maxSpawnDepth": 1,           // 最大嵌套深度 1-5
    "maxChildrenPerAgent": 5,     // 每个代理最大子代理数
    "maxConcurrent": 8,           // 全局并发上限
    "runTimeoutSeconds": 0,       // 运行超时（0=无限制）
    "archiveAfterMinutes": 60     // 自动归档时间
  }
}
```

### 3.6 Model Routing

- 设置 `agents.defaults.models` 后成为允许列表
- 未列出的模型无法使用
- 各 agent 可独立覆盖模型配置：`agents.list[].model`
- 图像模型独立配置：`agents.defaults.imageModel`

---

## 四、技能系统（Skills）

### 4.1 技能结构

每个技能是一个目录，包含 `SKILL.md` 文件：
```markdown
---
name: my-skill
description: 技能描述
requires:
  bins: [ffmpeg]
  env: [MY_API_KEY]
os: [darwin, linux]
---

技能使用说明和上下文...
```

### 4.2 加载优先级

1. 工作区技能（最高优先级）：`<workspace>/skills/`
2. 本地管理技能：`~/.openclaw/skills/`
3. 捆绑技能（最低优先级）

### 4.3 安装社区技能

通过 ClawHub（https://clawhub.com）：
```bash
clawhub install <skill-slug>      # 安装单个技能
clawhub update --all              # 批量更新
```

### 4.4 额外技能目录

```json5
{
  "skills": {
    "load": {
      "extraDirs": ["/path/to/custom-skills"],
      "watch": true,
      "watchDebounceMs": 1000
    }
  }
}
```

### 4.5 Per-Skill 覆盖配置

```json5
{
  "skills": {
    "entries": {
      "my-skill": {
        "enabled": true,
        "env": { "MY_API_KEY": "xxx" },
        "apiKey": "xxx"
      }
    },
    "allowBundled": ["skill-a", "skill-b"]  // 捆绑技能白名单
  }
}
```

### 4.6 安全注意

- 第三方技能视为不可信代码，安装前先阅读
- 环境变量和 API 密钥会注入宿主进程
- 沙箱中 skill 进程不继承宿主环境变量，需通过 `sandbox.docker.env` 配置

---

## 五、安全和权限

### 5.1 Exec 工具沙箱

```json5
{
  "agents": {
    "defaults": {
      "sandbox": {
        "mode": "all",             // off / non-main / all
        "scope": "agent",          // session / agent / shared
        "workspaceAccess": "ro"    // none / ro / rw
      }
    }
  }
}
```

### 5.2 Exec 审批

```json5
{
  "tools": {
    "exec": {
      "security": "deny",     // deny（默认拒绝）/ ask（每次提示）
      "ask": "always"          // 始终要求批准
    }
  }
}
```

### 5.3 文件系统限制

```json5
{
  "tools": {
    "fs": { "workspaceOnly": true },
    "exec": { "applyPatch": { "workspaceOnly": true } }
  }
}
```

### 5.4 推荐安全基线

```json5
{
  "tools": {
    "profile": "messaging",
    "deny": ["group:automation", "group:runtime", "group:fs", "sessions_spawn", "sessions_send"],
    "fs": { "workspaceOnly": true },
    "exec": { "security": "deny", "ask": "always" },
    "elevated": { "enabled": false }
  }
}
```

### 5.5 安全审计

```bash
openclaw security audit           # 基础检查
openclaw security audit --deep    # 深度检查
openclaw security audit --fix     # 自动修复权限
```

---

## 六、Gateway 性能优化

### 6.1 基础配置

```json5
{
  "gateway": {
    "port": 18789,
    "bind": "loopback",
    "auth": { "mode": "token", "token": "强密码" }
  }
}
```

### 6.2 连接稳定性

```json5
{
  "gateway": {
    "channelHealthCheckMinutes": 5,           // 健康检查间隔
    "channelStaleEventThresholdMinutes": 30,  // 判定失效阈值
    "channelMaxRestartsPerHour": 10           // 每小时最大重启次数
  }
}
```

### 6.3 热重载模式

```json5
{
  "gateway": {
    "configWatch": "hybrid"  // hybrid(默认) / hot / restart / off
  }
}
```

- **hybrid**：安全变更即时生效，关键变更自动重启
- **hot**：仅安全变更，不重启
- 大多数配置（channels/agents/models/tools）无需重启
- 仅基础设施变更（gateway server/discovery/plugins）需要重启

### 6.4 资源优化（2核2G 场景）

- 使用 `tools.profile: "messaging"` 或 `"minimal"` 减少工具加载
- 降低 `bootstrapMaxChars` 和 `bootstrapTotalMaxChars`
- 设置 session pruning 减少内存中的历史
- 用便宜/小模型做 compaction
- 限制 `subagents.maxConcurrent` 到 2-3
- cron 任务限制 `maxConcurrentRuns`
- 定期清理旧 session 和 cron 日志

---

## 七、高级功能

### 7.1 浏览器自动化

- 独立隔离的浏览器 profile（非个人浏览器）
- 支持多种 profile：`openclaw`（托管）、`user`（Chrome MCP 附加）、自定义
- 功能：标签控制、元素交互、截图、PDF、Cookie/存储管理、网络请求检查
- 远程浏览器：支持 CDP URL、Browserless.io、Browserbase
- 需要 Playwright 支持高级功能

### 7.2 设备管理（Nodes）

Nodes 是配套设备（macOS/iOS/Android/headless），通过 WebSocket 连接网关：

**主要功能**：
- 画布快照和导航
- 摄像头拍照/录像
- 屏幕录制（最长 60 秒）
- 位置获取
- 远程命令执行
- Android：短信/通知/联系人/日历/设备状态

**配置远程执行主机**：
```json5
{
  "tools": {
    "exec": {
      "node": "<node-id>",
      "host": "node"
    }
  }
}
```

### 7.3 图像生成和 TTS

```json5
{
  "agents": {
    "defaults": {
      "imageGenerationModel": "openai/dall-e-3"  // 或其他图像模型
    }
  }
}
```

### 7.4 Webhook 集成

**Hooks（内部事件钩子）**：
- 位置：`<workspace>/hooks/` 或 `~/.openclaw/hooks/`
- 事件类型：命令（/new /reset /stop）、会话、Agent、网关启动、消息
- 内置 hooks：`session-memory`、`bootstrap-extra-files`、`command-logger`、`boot-md`

**Webhooks（外部 HTTP）**：
```json5
{
  "hooks": {
    "token": "webhook密钥",
    "endpoints": [...]
  }
}
```

### 7.5 Cron 定时任务

```json5
{
  "cron": {
    "jobs": [{
      "schedule": "0 9 * * *",
      "task": "早安问候",
      "maxConcurrentRuns": 1
    }],
    "retention": { "hours": 24 }
  }
}
```

### 7.6 Model Failover

两阶段故障转移：
1. 当前提供商内轮换认证配置
2. 切换到 fallbacks 中的下一个模型

冷却策略：指数退避（1分钟 -> 5分钟 -> 25分钟 -> 1小时上限）
计费失败：5小时起步，翻倍增长，上限 24 小时

---

## 八、我们的行动建议

### 8.1 立即可做（解决 56000 token 问题）

1. **设置 `tools.profile: "messaging"`** — 预计减少 60-70% 工具定义 token
2. **精简 AGENTS.md/SOUL.md** — 控制在 2000 字符以内
3. **设置 `bootstrapMaxChars: 5000`** — 强制限制单文件注入量
4. **设置 `bootstrapTotalMaxChars: 30000`** — 限制总注入量
5. **启用 session pruning** — 减少历史工具结果的累积

### 8.2 中期优化

1. **配置 model routing** — 日常聊天用 Haiku，复杂任务用 Sonnet/Opus
2. **启用本地嵌入** — memory search 用本地模型，省 API 费用
3. **配置 compaction 用便宜模型** — 压缩时用 Haiku
4. **技能白名单** — `skills.allowBundled` 只启用需要的技能

### 8.3 长期规划

1. **浏览器自动化** — 让彗行能看网页
2. **Node 设备接入** — Mac/手机作为彗行的眼和手
3. **Sub-Agents** — 复杂任务拆分给子代理
4. **Webhook** — 外部系统触发彗行工作
