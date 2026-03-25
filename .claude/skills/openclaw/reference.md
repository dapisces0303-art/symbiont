# OpenClaw 完整参考手册

## CLI 完整命令树

### 核心命令
```
openclaw setup              # 初始化
openclaw onboard            # 新手引导（--install-daemon）
openclaw configure          # 配置向导（--section web等）
openclaw config get/set/unset/validate  # 非交互式配置
openclaw doctor             # 健康检查（--fix 自动修复）
openclaw dashboard          # 控制面板（--no-open 仅输出URL）
openclaw reset              # 重置（--reset-scope full）
openclaw update             # 更新OpenClaw
openclaw uninstall          # 卸载
openclaw --version          # 版本
openclaw completion         # Shell补全脚本
openclaw tui                # 终端UI
openclaw docs               # 文档搜索
```

### Gateway 管理
```
openclaw gateway run         # 前台运行
openclaw gateway start       # 启动服务
openclaw gateway stop        # 停止服务
openclaw gateway restart     # 重启服务
openclaw gateway status      # 状态+探测
openclaw gateway install     # 安装为系统服务
openclaw gateway uninstall   # 卸载系统服务
openclaw gateway health      # 健康检查
openclaw gateway probe       # 可达性探测
openclaw gateway discover    # Bonjour发现
openclaw gateway call <method>  # RPC调用
openclaw gateway usage-cost  # 使用成本汇总

# 常用选项
--port <port>        # 端口（默认18789）
--bind <mode>        # loopback/lan/tailnet/auto/custom
--auth <mode>        # none/token/password/trusted-proxy
--token <token>      # 认证token
--verbose            # 详细日志
--force              # 强制启动（kill占用端口的进程）
```

### Agent 和 Session
```
openclaw agent --message <text>     # 单次agent轮次
  --to <dest>                       # 投递目标
  --deliver                         # 启用投递
  --channel <name>                  # 投递频道
  --thinking <level>                # off/minimal/low/medium/high/xhigh
  --json                            # JSON输出
  --timeout <seconds>               # 超时

openclaw agents list                # 列出agent
openclaw agents add                 # 添加agent
openclaw agents delete              # 删除agent

openclaw sessions                   # 列出会话（--json）
openclaw sessions cleanup --dry-run # 预览清理
```

### 频道管理
```
openclaw channels list/status/add/remove
openclaw channels login/logout
openclaw pairing list/approve <channel> <CODE>
openclaw devices list/approve <requestId>
```

### 模型管理
```
openclaw models list/status/set
openclaw models auth
openclaw models fallbacks add/remove/clear
openclaw models aliases add/remove/list
openclaw models scan                 # 扫描OpenRouter免费模型
```

### 消息
```
openclaw message send \
  --channel feishu \
  --target 'user:ou_xxx' \
  --message '消息内容'
```

### Cron 定时任务
```
openclaw cron add       # 创建任务
openclaw cron list      # 列出任务（--all 含禁用的）
openclaw cron run <id>  # 立即执行（调试）
openclaw cron edit <id> # 编辑任务
openclaw cron rm <id>   # 删除任务
openclaw cron enable <id>   # 启用
openclaw cron disable <id>  # 禁用
openclaw cron runs --id <id> # 运行历史
openclaw cron status    # 调度器状态

# add 的完整选项
--name <name>           # 任务名
--cron <expr>           # cron表达式
--every <duration>      # 固定间隔（10m/1h等）
--at <when>             # 一次性（ISO时间或+duration）
--tz <iana>             # 时区
--message <text>        # agent消息
--channel <channel>     # 投递频道
--to <dest>             # 投递目标
--announce              # 启用投递
--delete-after-run      # 一次性任务完成后删除
--disabled              # 创建为禁用状态
--model <model>         # 模型覆盖
--agent <id>            # 指定agent
--session <target>      # main/isolated
--timeout-seconds <n>   # agent超时
--stagger <duration>    # 抖动窗口
--exact                 # 禁用抖动
--light-context         # 轻量上下文
--token <token>         # gateway token
```

### 插件管理
```
openclaw plugins list/inspect/status/doctor
openclaw plugins install <name>
openclaw plugins enable/disable <name>
openclaw plugins update --all
```

### 技能管理
```
openclaw skills install <slug>  # 从ClawHub安装
openclaw skills update --all
```

### 其他
```
openclaw browser          # 浏览器控制
openclaw nodes            # 配对节点
openclaw memory           # 向量搜索
openclaw security audit   # 安全审计
openclaw secrets          # 密钥管理
openclaw logs --follow    # 追踪日志
```

## 配置文件完整结构

```json5
{
  // === 元数据 ===
  meta: { lastTouchedVersion: "2026.3.13" },

  // === Agent 配置 ===
  agents: {
    defaults: {
      model: {
        primary: "provider/model-id",
        fallbacks: ["provider2/model-id2"]
      },
      models: {},                    // 模型允许列表
      bootstrapMaxChars: 20000,      // 单文件上限
      bootstrapTotalMaxChars: 150000, // 总上限
      heartbeat: {
        every: "30m",
        activeHours: { start: "08:00", end: "22:00" },
        target: "none",             // none/last/频道名
        isolatedSession: false,
        lightContext: false,
        ackMaxChars: 300
      },
      compaction: {
        mode: "safeguard",          // safeguard/auto
        model: "provider/model"
      },
      subagents: {
        model: "provider/model",
        maxConcurrent: 8,
        maxChildrenPerAgent: 5,
        archiveAfterMinutes: 60
      },
      blockStreamingDefault: true,
      blockStreamingBreak: "text_end",
      humanDelay: { min: 800, max: 2500 }
    },
    list: [
      { id: "main" },
      { id: "light", workspace: "/path", model: "provider/model" }
    ]
  },

  // === 频道 ===
  channels: {
    feishu: {
      accounts: {
        default: {
          appId: "cli_xxx",
          appSecret: "xxx",
          domain: "feishu",         // feishu 或 larksuite
          connection: "websocket",
          name: "彗行"
        }
      }
    }
  },

  // === 网关 ===
  gateway: {
    mode: "local",
    bind: "loopback",               // loopback/lan/tailnet/auto/custom
    port: 18789,
    reloadMode: "hybrid",           // hybrid/hot/restart/off
    auth: {
      mode: "token",               // token/password/trusted-proxy
      token: "xxx"
    },
    controlUi: {
      allowedOrigins: ["http://localhost:18789"], // 本机访问:ssh -L 18789:127.0.0.1:18789 root@39.98.60.193    password:
      basePath: "/"
    }
  },

  // === 工具 ===
  tools: {
    profile: "coding",             // full/coding/messaging/minimal
    allow: [],
    deny: [],
    exec: {
      host: "sandbox",             // sandbox/gateway/node
      security: "deny",            // deny/allowlist/full
      ask: "on-miss"               // off/on-miss/always
    },
    web: {
      search: {
        provider: "gemini",         // brave/gemini/duckduckgo/...
        maxResults: 5,
        cacheTtlMinutes: 15
      }
    }
  },

  // === 模型提供商 ===
  models: {
    mode: "merge",
    providers: {
      "provider-name": {
        baseUrl: "https://...",
        apiKey: "...",
        api: "openai-completions",
        models: [
          {
            id: "model-id",
            name: "显示名",
            reasoning: false,
            contextWindow: 200000,
            maxTokens: 16384,
            input: ["text", "image"]
          }
        ]
      }
    }
  },

  // === 插件 ===
  plugins: {
    enabled: true,
    entries: { feishu: { enabled: true } }
  },

  // === 会话 ===
  session: {
    dmScope: "per-channel-peer"     // main/per-peer/per-channel-peer
  },

  // === 命令 ===
  commands: {
    native: "auto",
    nativeSkills: "auto",
    restart: true,
    ownerDisplay: "raw"
  },

  // === 消息队列 ===
  queue: {
    mode: "collect",                // steer/followup/collect/interrupt
    debounceMs: 1000,
    cap: 20,
    drop: "summarize"
  },

  // === 日志 ===
  logging: {
    level: "info",
    consoleLevel: "warn",
    file: "/tmp/openclaw/openclaw-YYYY-MM-DD.log",
    redactSensitive: true
  },

  // === 沙箱 ===
  sandbox: {
    mode: "off",                    // off/non-main/all
    backend: "docker",              // docker/ssh/openshell
    scope: "agent"                  // session/agent/shared
  }
}
```

## 环境变量

### 搜索引擎API Key（systemd service中配置）
| 变量 | 提供商 | 需付费 |
|------|--------|--------|
| `GEMINI_API_KEY` | Google Gemini | 免费 |
| `BRAVE_API_KEY` | Brave Search | 免费额度 |
| `EXA_API_KEY` | Exa | 付费 |
| `TAVILY_API_KEY` | Tavily | 付费 |
| DuckDuckGo | 无需key | 免费 |

### 系统环境变量
| 变量 | 用途 |
|------|------|
| `OPENCLAW_GATEWAY_TOKEN` | CLI连接gateway的认证token |
| `OPENCLAW_STATE_DIR` | 覆盖状态目录 |
| `OPENCLAW_CONFIG_PATH` | 覆盖配置文件路径 |
| `OPENCLAW_LOG_LEVEL` | 日志级别 |
| `OPENCLAW_ALLOW_INSECURE_PRIVATE_WS` | 允许非安全WS连接 |
| `VOLCANO_ENGINE_API_KEY` | 火山引擎API Key |
| `HTTPS_PROXY` | HTTPS代理（当前：`http://127.0.0.1:7890`，mihomo） |

### 代理配置注意事项（CRITICAL）
- **只能设`HTTPS_PROXY`，不能设`HTTP_PROXY`**：`HTTP_PROXY`会破坏gateway的WebSocket监听
- 当前方案：服务器运行mihomo代理服务（端口7890），openclaw.service中仅设置`HTTPS_PROXY`
- 管理脚本：`openclaw/gateway/proxy-manage.sh`（status/restart/test/update/logs）
- mihomo配置：`/etc/mihomo/config.yaml`
- mihomo服务：`/etc/systemd/system/mihomo.service`
- Clash订阅更新需从本机下载（服务器被Cloudflare拦截），使用`proxy-manage.sh update`

### .env文件加载优先级
1. 进程环境（systemd Environment=）
2. 当前目录 `.env`
3. `~/.openclaw/.env`
4. 配置文件 `env` 块

**注意**：systemd service不会自动加载 `~/.openclaw/.env`，需要在service文件中用 `Environment=` 或 `EnvironmentFile=` 显式配置。

## 工具组快捷方式

| 组名 | 包含工具 |
|------|----------|
| `group:runtime` | exec, bash, process |
| `group:fs` | read, write, edit, apply_patch |
| `group:sessions` | sessions_spawn, sessions_*, agents_list |
| `group:memory` | memory_search, memory_get |
| `group:web` | web_search, web_fetch |
| `group:ui` | browser, canvas |
| `group:automation` | cron, gateway |
| `group:messaging` | message |
| `group:nodes` | nodes |
| `group:openclaw` | 所有内置工具 |

## 已知限制和注意事项

1. **火山引擎模型限制**：不支持cron/apply_patch工具的function calling，也无法理解exec+CLI的间接操作
2. **bind=lan时CLI不稳定**：保持loopback模式，Dashboard通过SSH隧道访问
3. **配置自动覆盖**：gateway检测到配置变更可能自动添加字段，注意检查
4. **心跳消耗token**：每30分钟一次，使用火山引擎（免费）不影响成本
5. **sessions_spawn成本**：Claude模型的spawn每次工具调用都是付费请求，需严格控制
6. **AGENTS.md默认模板7809字符**：如需精简可自定义替换
