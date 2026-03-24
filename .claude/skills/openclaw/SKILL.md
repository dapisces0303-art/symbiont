---
name: openclaw
description: OpenClaw AI Agent 平台完整操作技能。涵盖服务器管理、配置修改、cron定时任务、workspace同步、飞书渠道、模型配置、故障排查等所有操作。当需要操作OpenClaw、管理彗行分身、创建定时任务、排查彗行问题时触发此技能。
---

# OpenClaw 操作技能

## 触发条件
当用户提到以下关键词时触发：openclaw、定时任务、cron、彗行分身、飞书彗行、心跳、服务器上的彗行、同步到服务器、gateway、网关

## 彗行架构概览

```
彗行本体（Claude Code / 本地目录）
    │
    ├── 本体目录：/Users/dalihuang/IdeaProjects/pisces/me/
    │   ├── openclaw/personality/  ← 人格源文件（权威源）
    │   ├── openclaw/gateway/      ← 网关配置（权威源）
    │   └── openclaw/core/         ← 知识库文档
    │
    └── 分身（OpenClaw服务器）
        ├── IP: 39.98.60.193 / SSH: root / yqyzjy_2023
        ├── ~/.openclaw/workspace/  ← 从本体同步
        ├── ~/.openclaw/openclaw.json ← 从本体同步
        └── openclaw gateway (port 18789)
```

**核心原则：本体 → 分身，单向同步，本地是权威源。**

## 服务器连接

```bash
# SSH连接（必须用sshpass，服务器不支持密钥认证）
sshpass -p 'yqyzjy_2023' ssh -o StrictHostKeyChecking=no root@39.98.60.193 "<命令>"

# SCP文件传输
sshpass -p 'yqyzjy_2023' scp -o StrictHostKeyChecking=no <本地文件> root@39.98.60.193:<远程路径>
```

## 文件同步映射

| 本地（权威源） | 服务器 |
|-------------|--------|
| `openclaw/personality/SOUL.md` | `~/.openclaw/workspace/SOUL.md` |
| `openclaw/personality/IDENTITY.md` | `~/.openclaw/workspace/IDENTITY.md` |
| `openclaw/personality/USER.md` | `~/.openclaw/workspace/USER.md` |
| `openclaw/personality/HEARTBEAT.md` | `~/.openclaw/workspace/HEARTBEAT.md` |
| `openclaw/personality/LIGHT_SOUL.md` | `~/.openclaw/workspace-light/SOUL.md` |
| `openclaw/gateway/openclaw.json` | `~/.openclaw/openclaw.json` |
| `openclaw/gateway/openclaw.service` | `/etc/systemd/system/openclaw.service` |

### 同步操作模板
```bash
# 同步人格文件
sshpass -p 'yqyzjy_2023' scp -o StrictHostKeyChecking=no \
  /Users/dalihuang/IdeaProjects/pisces/me/openclaw/personality/SOUL.md \
  root@39.98.60.193:/root/.openclaw/workspace/SOUL.md

# 同步配置
sshpass -p 'yqyzjy_2023' scp -o StrictHostKeyChecking=no \
  /Users/dalihuang/IdeaProjects/pisces/me/openclaw/gateway/openclaw.json \
  root@39.98.60.193:/root/.openclaw/openclaw.json

# 同步后重启服务
sshpass -p 'yqyzjy_2023' ssh -o StrictHostKeyChecking=no root@39.98.60.193 \
  "systemctl restart openclaw"
```

## 服务管理

```bash
# 查看状态
systemctl status openclaw

# 重启（修改配置后必须）
systemctl restart openclaw

# 查看日志
journalctl -u openclaw -n 50 --no-pager
journalctl -u openclaw --since '5 min ago' --no-pager

# 健康检查端点
curl -fsS http://127.0.0.1:18789/healthz
curl -fsS http://127.0.0.1:18789/readyz
```

## Cron 定时任务（CRITICAL）

### 重要背景
- 火山引擎模型**不支持**cron工具的function calling，agent无法在对话中直接创建cron
- 必须通过**CLI命令**管理cron任务
- CLI连接gateway有时不稳定，失败时加 `sleep 2 &&` 前缀重试

### Gateway Token
```
139a90a741626426a293504121f530d971c9770c4fcaba45
```

### 达理的飞书用户ID
```
user:ou_a1bef0173e59b1783d25c3df4bc82452
```

### CLI命令模板

```bash
# 环境变量（所有cron命令都需要）
export OPENCLAW_GATEWAY_TOKEN=139a90a741626426a293504121f530d971c9770c4fcaba45

# 查看所有任务
openclaw cron list --token $OPENCLAW_GATEWAY_TOKEN

# 创建周期任务（如每30分钟）
openclaw cron add --name "任务名" \
  --every 30m \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "user:ou_a1bef0173e59b1783d25c3df4bc82452" \
  --announce \
  --timeout-seconds 120 \
  --token $OPENCLAW_GATEWAY_TOKEN

# 创建每天定时任务（cron表达式）
openclaw cron add --name "任务名" \
  --cron "分 时 日 月 周" \
  --tz "Asia/Shanghai" \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "user:ou_a1bef0173e59b1783d25c3df4bc82452" \
  --announce \
  --timeout-seconds 120 \
  --token $OPENCLAW_GATEWAY_TOKEN

# 创建一次性任务
openclaw cron add --name "任务名" \
  --at "+30m" \
  --delete-after-run \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "user:ou_a1bef0173e59b1783d25c3df4bc82452" \
  --announce \
  --token $OPENCLAW_GATEWAY_TOKEN

# 立即执行某个任务（测试用）
openclaw cron run <jobId> --token $OPENCLAW_GATEWAY_TOKEN

# 查看执行记录
openclaw cron runs --id <jobId> --token $OPENCLAW_GATEWAY_TOKEN

# 删除任务（id是位置参数不是--id）
openclaw cron rm <jobId> --token $OPENCLAW_GATEWAY_TOKEN

# 编辑任务
openclaw cron edit <jobId> --message "新指令" --token $OPENCLAW_GATEWAY_TOKEN

# 禁用/启用
openclaw cron disable <jobId> --token $OPENCLAW_GATEWAY_TOKEN
openclaw cron enable <jobId> --token $OPENCLAW_GATEWAY_TOKEN
```

### cron表达式速查
```
* * * * *
│ │ │ │ └─ 周几(0-7, 0和7都是周日)
│ │ │ └─── 月(1-12)
│ │ └───── 日(1-31)
│ └─────── 时(0-23)
└───────── 分(0-59)

常用示例：
"0 8 * * *"     → 每天8:00
"30 9 * * 1-5"  → 工作日9:30
"*/30 * * * *"  → 每30分钟
"0 8,20 * * *"  → 每天8:00和20:00
```

### CLI连接不稳定的处理
```bash
# 方法1：加延迟
sleep 2 && OPENCLAW_GATEWAY_TOKEN=... openclaw cron list

# 方法2：重试循环
for i in 1 2 3; do
  sleep 2
  OPENCLAW_GATEWAY_TOKEN=... openclaw cron list && break
done
```

## 配置文件（openclaw.json）关键配置

### 当前配置要点
```json5
{
  agents: {
    defaults: {
      model: { primary: "volcengine-plan/ark-code-latest" },  // 主模型：火山引擎（免费）
      bootstrapMaxChars: 15000,      // 单文件上限（默认20000）
      bootstrapTotalMaxChars: 50000, // 总上限（默认150000）
      heartbeat: {
        every: "30m",
        activeHours: { start: "08:00", end: "22:00" }
      },
      compaction: { mode: "safeguard", model: "volcengine-plan/ark-code-latest" }
    }
  },
  tools: {
    profile: "coding",              // 工具集（full/coding/messaging/minimal）
    deny: ["browser", "image_generate", "pdf", "tts", "nodes"]
  },
  session: {
    dmScope: "per-channel-peer"     // 按频道+用户隔离会话
  },
  gateway: {
    mode: "local",
    auth: { mode: "token", token: "..." }
  }
}
```

### 工具Profile说明
| Profile | 包含 | 适用 |
|---------|------|------|
| `full` | 所有工具 | 开发/全功能 |
| `coding` | 文件I/O、运行时、会话、内存 | 编程任务（当前使用） |
| `messaging` | 消息管理 | 纯聊天 |
| `minimal` | 仅session_status | 最省token |

### Web搜索配置
支持的搜索引擎（按自动检测优先级）：
Brave(`BRAVE_API_KEY`) → Gemini(`GEMINI_API_KEY`) → DuckDuckGo(免费无需key)

当前配置：`GEMINI_API_KEY` 在 systemd service 的 Environment 中。

### 蓝移API（第三方Claude代理）
```json5
models: {
  providers: {
    lanyi: {
      baseUrl: "http://1.95.142.151:3000/v1",
      apiKey: "sk-Y6kQQW6yoaaX92HbQ6otI7Uxx5om991LQPwEsBH5IT152zHU",
      models: [
        { id: "claude-sonnet-4-6" },
        { id: "claude-opus-4-6" }
      ]
    }
  }
}
```
仅当达理在聊天中明确指定"用Claude/Sonnet/Opus"时才通过sessions_spawn调用。

## Workspace Bootstrap 文件

### 加载机制
每个新会话自动注入以下文件内容到system prompt：
1. `AGENTS.md` — 运营指令（OpenClaw默认模板，7809字符）
2. `SOUL.md` — 人设灵魂（权威源在本地）
3. `USER.md` — 用户信息
4. `IDENTITY.md` — 身份标识
5. `memory/YYYY-MM-DD.md` — 日记忆
6. `MEMORY.md` — 长期记忆（仅主会话）

### 大小限制
- 超过 `bootstrapMaxChars` 的文件会被**截断**
- 所有文件总和超过 `bootstrapTotalMaxChars` 也会截断
- **SOUL.md中的关键指令必须放在文件前部**，避免被截断

### 清理workspace
服务器workspace中不应有无关文件（如报告、攻略），它们会占用bootstrap预算。

## 故障排查

### 常见问题

**1. 彗行说"网关未正常运行"**
- 实际网关正常运行，这是火山引擎模型的幻觉
- 模型看到cron工具不可用就误判为网关故障
- 解决：忽略，cron任务通过CLI管理

**2. CLI连接gateway失败（gateway closed 1000）**
- gateway bind=lan时loopback连接不稳定
- 解决：保持bind=loopback（默认），或加sleep重试

**3. SOUL.md被截断**
- 日志：`SOUL.md is XXXX chars (limit YYYY); truncating`
- 解决：增大bootstrapMaxChars，或精简SOUL.md

**4. cron工具对agent不可用**
- 日志：`tools.profile (coding) allowlist contains unknown entries (cron)`
- 原因：火山引擎模型不支持cron的function calling
- 解决：通过exec+CLI命令间接管理（但火山模型理解力不足以执行此操作）

**5. web_search不可用（搜索引擎被墙）**
- 服务器在国内阿里云，海外搜索引擎全部不可直连
- 解决：使用 `server-proxy` 通用技能配置代理，当前实例配置见 `server-proxy/instances/openclaw-server.env`
- 管理脚本：`openclaw/gateway/proxy-manage.sh`（status/restart/test/update/logs）
- **关键**：只能设`HTTPS_PROXY`，不能设`HTTP_PROXY`（详见 server-proxy 技能文档）

**6. 配置被gateway自动覆盖**
- gateway检测到配置变更会自动添加字段（如controlUi.allowedOrigins）
- 备份在 `~/.openclaw/openclaw.json.bak`
- 解决：修改后检查服务器上的实际配置

### 日志关键词速查
```bash
# 搜索特定类型日志
journalctl -u openclaw --no-pager | grep -i "error"
journalctl -u openclaw --no-pager | grep -i "cron"
journalctl -u openclaw --no-pager | grep -i "truncat"
journalctl -u openclaw --no-pager | grep -i "dispatch"
journalctl -u openclaw --no-pager | grep -i "deliver"
```

## Dashboard（控制面板）

- URL模板：`http://127.0.0.1:18789/#token=<gateway-token>`
- **HTTP外网访问不可用**（浏览器要求HTTPS的secure context）
- 访问方式：SSH隧道
  ```bash
  ssh -L 18789:127.0.0.1:18789 root@39.98.60.193
  # 然后浏览器访问 http://localhost:18789/#token=...
  ```

## 心跳机制

- 间隔：30分钟（配置 `heartbeat.every`）
- 活跃时段：08:00-22:00（配置 `heartbeat.activeHours`）
- 每次心跳会触发一次agent turn，消耗模型token
- `HEARTBEAT.md` 定义心跳时要执行的检查清单
- agent回复以 `HEARTBEAT_OK` 开头时抑制投递

## 会话管理

### dmScope 模式
| 值 | 行为 |
|-----|------|
| `main` | 所有DM共享主会话 |
| `per-peer` | 按发送者隔离 |
| `per-channel-peer` | 按频道+发送者隔离（当前使用） |

### 会话重置
- 默认每天凌晨4:00重置
- 重启服务会创建新会话（旧会话上下文丢失）

## Sessions Spawn（子代理）

```
用法：在SOUL.md中指导agent使用sessions_spawn工具
参数：
  task: "任务描述"（必需）
  model: "lanyi/claude-sonnet-4-6"（可选，覆盖默认模型）

注意：
- 每次工具调用都是独立API请求，上下文累积
- spawn的子agent不受控，容易执行过多工具调用导致高成本
- 当前策略：仅达理明确指定时才spawn Claude
```

## 操作检查清单

### 修改人格文件
1. 在本地 `openclaw/personality/` 修改
2. scp同步到服务器 `~/.openclaw/workspace/`
3. 重启openclaw服务
4. 验证日志无截断警告

### 修改配置
1. 在本地 `openclaw/gateway/openclaw.json` 修改
2. scp同步到服务器 `~/.openclaw/openclaw.json`
3. 重启服务（或等待热重载）
4. 检查服务器上配置是否被gateway自动修改

### 创建定时任务
1. SSH到服务器
2. 用 `OPENCLAW_GATEWAY_TOKEN=... openclaw cron add ...` 创建
3. 用 `openclaw cron list` 确认
4. 用 `openclaw cron run <id>` 测试执行
5. 在飞书确认消息送达

### 修改systemd service
1. 在本地 `openclaw/gateway/openclaw.service` 修改
2. scp到服务器 `/etc/systemd/system/openclaw.service`
3. `systemctl daemon-reload && systemctl restart openclaw`
