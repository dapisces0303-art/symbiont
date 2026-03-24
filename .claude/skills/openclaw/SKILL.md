---
name: openclaw
description: "OpenClaw AI Agent 平台完整操作技能。涵盖服务器管理、配置修改、cron定时任务、workspace同步、飞书渠道、模型配置、故障排查等所有操作。当需要操作OpenClaw、管理彗行分身、创建定时任务、排查彗行问题时触发此技能。"
---

# OpenClaw 操作技能

## 触发条件
当用户提到以下关键词时触发：openclaw、定时任务、cron、彗行分身、飞书彗行、心跳、服务器上的彗行、同步到服务器、gateway、网关

## 配置加载
执行操作前，**必须先读取 config.json**，获取服务器地址、渠道参数等可变配置。
敏感信息（密码、token、API key）不在 config 中，见 `secrets_note` 字段指引。

## 彗行架构概览

```
彗行本体（Claude Code / 本地目录）
    │
    ├── 本体目录：/Users/dalihuang/IdeaProjects/pisces/me/
    │   ├── openclaw/personality/  ← 人格源文件（权威源）
    │   ├── openclaw/gateway/      ← 网关配置模板
    │   └── openclaw/core/         ← 知识库文档
    │
    └── 分身（OpenClaw服务器）—— 通过 Git 同步
        ├── /root/me/              ← Git 仓库（定时 pull）
        ├── ~/.openclaw/workspace/ ← 符号链接到 repo
        ├── ~/.openclaw/openclaw.json ← 手动维护（含密钥）
        └── openclaw gateway (port 见 config.json)
```

**核心原则：Git 仓库是权威源，服务器通过 git pull + deploy.sh 自动同步。**

## 服务器连接

```bash
# SSH连接（密码见 server-proxy/instances/openclaw-server.env）
sshpass -p '<SSH_PASS>' ssh -o StrictHostKeyChecking=no <ssh_user>@<server.ip> "<命令>"
```

## 同步机制（Git-based）

服务器已配置 cron 定时同步：`git pull + deploy.sh`。

### 日常同步流程
1. 本地修改人格/配置文件
2. git commit + push（git 技能自动处理）
3. 服务器 cron 自动 pull + deploy（最长5分钟延迟）
4. 人格文件通过符号链接即时生效，无需重启

### 手动触发同步（快捷命令）

当达理说"同步分身"、"更新分身"、"推送到分身"等意图时，直接执行：

```bash
# 一键同步：push本地变更 + 触发服务器pull
# 步骤1：确保本地已push（git技能处理）
# 步骤2：SSH触发服务器同步
sshpass -p '<SSH_PASS>' ssh -o StrictHostKeyChecking=no <ssh_user>@<server.ip> \
  "cd /root/me && git pull && bash deploy.sh"
```

**注意**：人格文件（USER.md/SOUL.md等）是符号链接，pull后立即生效，无需重启。
如需重启openclaw服务，追加：`&& systemctl restart openclaw`

### 需要重启的场景
- 修改 `openclaw.json`（配置文件）
- 修改 systemd service 文件
- 人格文件**不需要**重启（符号链接直读）

## 服务管理

```bash
# 查看状态
systemctl status openclaw

# 重启（修改配置后必须）
systemctl restart openclaw

# 查看日志
journalctl -u openclaw -n 50 --no-pager
journalctl -u openclaw --since '5 min ago' --no-pager

# 健康检查
curl -fsS http://127.0.0.1:<gateway_port>/healthz
curl -fsS http://127.0.0.1:<gateway_port>/readyz
```

## Cron 定时任务（CRITICAL）

### 重要背景
- 火山引擎模型**不支持**cron工具的function calling
- 必须通过**CLI命令**管理cron任务
- CLI连接gateway有时不稳定，失败时加 `sleep 2 &&` 前缀重试

### CLI命令模板

```bash
# 环境变量（所有cron命令都需要，token值见服务器 ~/.openclaw/openclaw.json 的 gateway.auth.token）
export OPENCLAW_GATEWAY_TOKEN=<gateway_token>

# 查看所有任务
openclaw cron list --token $OPENCLAW_GATEWAY_TOKEN

# 创建周期任务（如每30分钟）
openclaw cron add --name "任务名" \
  --every 30m \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "<channels.feishu.user_id>" \
  --announce \
  --timeout-seconds 120 \
  --token $OPENCLAW_GATEWAY_TOKEN

# 创建每天定时任务（cron表达式）
openclaw cron add --name "任务名" \
  --cron "分 时 日 月 周" \
  --tz "Asia/Shanghai" \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "<channels.feishu.user_id>" \
  --announce \
  --timeout-seconds 120 \
  --token $OPENCLAW_GATEWAY_TOKEN

# 创建一次性任务
openclaw cron add --name "任务名" \
  --at "+30m" \
  --delete-after-run \
  --message "agent要执行的指令" \
  --channel feishu \
  --to "<channels.feishu.user_id>" \
  --announce \
  --token $OPENCLAW_GATEWAY_TOKEN

# 其他操作
openclaw cron run <jobId> --token $OPENCLAW_GATEWAY_TOKEN      # 立即执行
openclaw cron runs --id <jobId> --token $OPENCLAW_GATEWAY_TOKEN # 执行记录
openclaw cron rm <jobId> --token $OPENCLAW_GATEWAY_TOKEN        # 删除
openclaw cron edit <jobId> --message "新指令" --token $OPENCLAW_GATEWAY_TOKEN  # 编辑
openclaw cron disable <jobId> --token $OPENCLAW_GATEWAY_TOKEN   # 禁用
openclaw cron enable <jobId> --token $OPENCLAW_GATEWAY_TOKEN    # 启用
```

### cron表达式速查
```
* * * * *
│ │ │ │ └─ 周几(0-7, 0和7都是周日)
│ │ │ └─── 月(1-12)
│ │ └───── 日(1-31)
│ └─────── 时(0-23)
└───────── 分(0-59)

常用：
"0 8 * * *"     → 每天8:00
"30 9 * * 1-5"  → 工作日9:30
"*/30 * * * *"  → 每30分钟
"0 8,20 * * *"  → 每天8:00和20:00
```

### CLI连接不稳定的处理
```bash
# 加延迟重试
for i in 1 2 3; do sleep 2 && openclaw cron list --token $OPENCLAW_GATEWAY_TOKEN && break; done
```

## 配置文件（openclaw.json）关键配置

```json5
{
  agents: {
    defaults: {
      model: { primary: "<models.primary>" },
      bootstrapMaxChars: 15000,
      bootstrapTotalMaxChars: 50000,
      heartbeat: {
        every: "<heartbeat.interval>",
        activeHours: "<heartbeat.active_hours>"
      }
    }
  },
  tools: {
    profile: "coding",   // full/coding/messaging/minimal
    deny: ["browser", "image_generate", "pdf", "tts", "nodes"]
  },
  session: {
    dmScope: "per-channel-peer"  // main/per-peer/per-channel-peer
  }
}
```

## Workspace Bootstrap

每个新会话自动注入以下文件：
1. `AGENTS.md` — 运营指令（OpenClaw默认模板）
2. `SOUL.md` — 人设灵魂
3. `USER.md` — 用户信息
4. `IDENTITY.md` — 身份标识
5. `HEARTBEAT.md` — 心跳任务

**大小限制**：超过 `bootstrapMaxChars` 的文件被截断，关键指令放文件前部。

## 故障排查

| 现象 | 原因 | 解决 |
|------|------|------|
| 彗行说"网关未正常运行" | 火山模型幻觉（cron工具不可用被误判） | 忽略，cron通过CLI管理 |
| CLI连接失败(gateway closed 1000) | loopback连接不稳定 | sleep重试 |
| SOUL.md被截断 | 超过bootstrapMaxChars | 增大限额或精简 |
| web_search不可用 | 搜索引擎被墙 | 使用 server-proxy 技能配置代理 |
| 配置被gateway自动覆盖 | gateway检测变更自动添加字段 | 修改后检查实际配置 |
| 人格文件更新后分身无感知 | symlink指向workspace外部被静默忽略 | deploy.sh必须用cp复制，不能用ln符号链接 |
| bootstrap文件未注入 | OpenClaw只认workspace内的真实文件 | 确保文件是cp复制而非symlink |

```bash
# 日志关键词速查
journalctl -u openclaw --no-pager | grep -i "error\|cron\|truncat\|dispatch\|deliver"
```

## 操作检查清单

### 修改人格文件
1. 本地 `openclaw/personality/` 修改 → commit + push
2. 等待服务器 cron 同步（或手动 `cd /root/me && git pull && bash deploy.sh`）
3. deploy.sh 会复制文件到 workspace（**不能用 symlink，OpenClaw 会静默忽略**）
4. bootstrap 每轮注入，无需重启服务或重置 session

### 修改配置
1. 本地修改 `openclaw/gateway/openclaw.json.template`（模板）
2. SSH 到服务器修改 `~/.openclaw/openclaw.json`（含真实密钥）
3. 重启服务：`systemctl restart openclaw`
4. 检查配置是否被gateway自动修改

### 创建定时任务
1. SSH到服务器
2. `OPENCLAW_GATEWAY_TOKEN=<token> openclaw cron add ...`
3. `openclaw cron list` 确认
4. `openclaw cron run <id>` 测试
5. 飞书确认消息送达
