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
## OpenClaw 升级踩坑（CRITICAL）

**核心教训：OpenClaw 升级会改配置 schema 和默认部署形态，旧配置块即使语法合法也可能被新版静默忽略**。2026-04-29 14:45 升级到 2026.4.26 同时撞上了两个坑，上午能用、下午整套飞书 outbound 全停。

### 坑 1：双 systemd 抢端口

升级在某个版本附带了**用户级 systemd 单元** `~/.config/systemd/user/openclaw-gateway.service`，与系统级 `/etc/systemd/system/openclaw.service` 同时 enabled，都监听 `127.0.0.1:18789`：

```
用户级 systemd (PID 1056) ──> openclaw-gateway.service (enabled) ──> 占住 18789 ✓
系统级 systemd (PID 1)    ──> openclaw.service (enabled)         ──> EADDRINUSE 反复挂 ✗
```

健康检查 `/healthz` 仍然 `{"ok":true}`（用户级实例在响应），但 `systemctl status openclaw` 显示 `restart counter is at 40+`，飞书消息时通时不通。

**诊断**：
```bash
# 1. 确认是不是双 systemd
ss -ltnp | grep 18789                              # 看占用进程的 PID
ps -fp <PID>                                        # 看 PPID — 1=systemd系统级，1056等=systemd --user
systemctl --user list-unit-files | grep openclaw   # 用户级单元清单
ls ~/.config/systemd/user/ | grep openclaw         # 物理单元文件
systemctl show openclaw -p NRestarts                # NRestarts 飙升即坐实
```

**修复**（保留系统级，禁掉用户级）：
```bash
XDG_RUNTIME_DIR=/run/user/0 systemctl --user disable --now openclaw-gateway.service
systemctl restart openclaw
```

### 坑 2：飞书 channel 配置位置迁移

新版 (2026.4.26) 飞书 plugin 源码 `isFeishuConfigured(cfg)` 直接读 `cfg.channels?.feishu`，**不再读** `plugins.entries.feishu.config`。配置位置变化：

| 版本 | 飞书账号配置路径 |
|------|------------------|
| 旧版（2026.4.25 及之前） | `plugins.entries.feishu.config.accounts.<id>.*` |
| 新版（2026.4.26+） | `channels.feishu.accounts.<id>.*` |

旧配置块不会自动迁移，新版找不到 `channels.feishu` 就跳过 outbound 装配，错误特征：

```
ERROR [gateway/heartbeat] heartbeat failed: Outbound not configured for channel: feishu
WARN  [gateway/delivery-recovery] Delivery <uuid> hit permanent error — moving to failed/: Outbound not configured for channel: feishu
```

`openclaw doctor` 直接告诉你：`Feishu: not configured`。
`openclaw channels capabilities --channel feishu` 显示 `Status: not configured, enabled`。

**修复**（用 `openclaw config set` 走官方校验，不要 jq 手改）：
```bash
openclaw config set channels.feishu '{
  "enabled": true,
  "defaultAccount": "default",
  "accounts": {
    "default": {
      "enabled": true,
      "name": "彗行",
      "appId": "<app_id>",
      "appSecret": "<app_secret>",
      "domain": "feishu",
      "connectionMode": "websocket"
    }
  }
}' --strict-json

openclaw config validate          # 看到 "Config valid" 才算通过
systemctl restart openclaw
```

**字段速查（飞书 channel.feishu.accounts.<id>，源码 schema 验证）**：
- `appId` / `appSecret`：必需
- `domain`: `"feishu"` 或 `"lark"` 或 URI
- `connectionMode`: `"websocket"` 或 `"webhook"`
- **`verificationToken` / `encryptKey`：仅 webhook 模式必需，websocket 模式不要**（源码：webhook 才校验这两个）
- `renderMode` / `streaming` / `replyInThread` / `typingIndicator`：可选

### 升级后健康巡检 SOP

每次 OpenClaw 升级（手动或自动）后，必跑这一套：

```bash
# 1. 单实例验证（无双systemd）
ss -ltnp | grep 18789
systemctl --user list-unit-files 2>/dev/null | grep openclaw  # 应该没有，或全部 disabled

# 2. 服务健康
systemctl show openclaw -p NRestarts,ActiveEnterTimestamp     # NRestarts应为0
curl -fsS http://127.0.0.1:18789/healthz
curl -fsS http://127.0.0.1:18789/readyz                       # ready=true & failing=[]

# 3. doctor 全量诊断（关键！会列出 "<channel>: not configured" 等）
openclaw doctor
openclaw plugins doctor

# 4. channel 实战状态（对每个使用中的 channel）
openclaw channels list                                         # "Chat channels:" 下要有条目
openclaw channels status                                       # "enabled, configured, running"
openclaw channels capabilities --channel feishu                # "Probe: ok"

# 5. 端到端发消息验证
openclaw message send --channel feishu --target "<user_id>" --message "升级巡检"
# 期望输出：✅ Sent via Feishu. Message ID: om_xxx
```

### 自助恢复工具速查

升级翻车不要凭直觉手改 JSON，OpenClaw 自带的工具是首选：

| 命令 | 用途 |
|------|------|
| `openclaw doctor` | 整机健康诊断（会显式列出 channel 是否 configured） |
| `openclaw plugins doctor` | plugin 加载问题 |
| `openclaw plugins inspect <id>` | 单个 plugin 详情（status/source/origin/version） |
| `openclaw config validate` | schema 校验当前配置 |
| `openclaw config set <path> <value> [--strict-json]` | 走官方校验写入（替代手改 jq） |
| `openclaw config get <path>` | 读取配置项 |
| `openclaw config schema` | 打印完整 JSON schema |
| `openclaw channels list / status / capabilities` | channel 配置/连通性/能力 |
| `openclaw channels add --channel <name> ...` | 非交互注册 channel account |
| `openclaw message send --channel <name> --target <id> --message <text>` | 端到端发测试消息 |

### 关键文件位置（排障速查）

| 路径 | 作用 |
|------|------|
| `~/.openclaw/openclaw.json` | 主配置（含密钥） |
| `~/.openclaw/openclaw.json.bak*` | 自动备份链 |
| `~/.openclaw/openclaw.json.last-good` | OpenClaw 自动维护的"上次成功加载"快照，reload 失败时自动回滚到此 |
| `~/.openclaw/openclaw.json.clobbered.<ts>` | 被判定 invalid 的写入会被隔离到这里（不丢） |
| `~/.openclaw/logs/config-audit.jsonl` | 配置变更/读取审计日志（含 `suspicious:[]` 字段） |
| `~/.openclaw/plugins/installs.json` | plugin 安装记录（含 manifest 路径、enabled、startup 配置） |
| `/tmp/openclaw/openclaw-<YYYY-MM-DD>.log` | 详细 JSON 日志（journalctl 看不到的 ERROR/WARN 在这里） |
| `/usr/lib/node_modules/openclaw/dist/extensions/<id>/` | plugin 源码（升级时间戳即升级时间） |

