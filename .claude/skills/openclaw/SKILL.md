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
    │   ├── 彗行/SOUL.md               ← 灵魂核心（唯一权威源·deploy 组装进 workspace/SOUL.md）
    │   ├── 达理/USER.md               ← 达理画像（唯一权威源·deploy 单源复制进 workspace/USER.md）
    │   ├── 分身彗行/人格/SOUL.特化.md  ← 分身特化段（仅分身特有，组装用）
    │   ├── 分身彗行/openclaw/网关/    ← 网关配置模板
    │   └── 分身彗行/openclaw/核心机制/ ← 知识库文档
    │
    └── 分身（OpenClaw服务器）—— 通过 Git 同步
        ├── /root/me/              ← Git 仓库（定时 pull）
        ├── ~/.openclaw/workspace/ ← deploy.sh cp 复制（非符号链接）
        ├── ~/.openclaw/openclaw.json ← 手动维护（含密钥）
        └── openclaw gateway (port 见 config.json)
```

**核心原则：Git 仓库是权威源，服务器通过 git pull + deploy.sh 自动同步。**

## 服务器连接

**2026-04-29 起仅密钥登录，密码登录已被服务器禁用。**

参数（含密钥路径）见：[server-proxy/instances/openclaw-server.env](../server-proxy/instances/openclaw-server.env)

```bash
# 加载实例参数
source .claude/skills/server-proxy/instances/openclaw-server.env

# SSH 连接（首次需 chmod 600 $SSH_KEY）
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $SSH_USER@$SERVER "<命令>"
```

私钥文件 `claude/claude-key.pem` 已加入 `.gitignore`（`*.pem` 通配），禁止提交。

## 同步机制（Git-based）

服务器已配置 cron 定时同步：`git pull + deploy.sh`。

### 日常同步流程
1. 本地修改权威源（灵魂核心→`彗行/SOUL.md`、达理画像→`达理/USER.md`、分身特化→`分身彗行/人格/SOUL.特化.md`、配置→网关模板）
2. git commit + push（git 技能自动处理）
3. 服务器 cron 自动 pull + deploy（最长5分钟延迟）
4. `deploy.sh` 用 **cp 复制 / 构建时组装**生成 workspace 文件（**非符号链接**），bootstrap 每轮注入即生效，无需重启

### 手动触发同步（快捷命令）

当达理说"同步分身"、"更新分身"、"推送到分身"等意图时，直接执行：

```bash
# 一键同步：push本地变更 + 触发服务器pull
# 步骤1：确保本地已push（git技能处理）
# 步骤2：SSH触发服务器同步
source .claude/skills/server-proxy/instances/openclaw-server.env
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $SSH_USER@$SERVER \
  "cd /root/me && git pull && bash 分身彗行/服务器/deploy.sh"
```

**注意**：人格文件（SOUL.md/USER.md 等）由 deploy.sh **cp 复制/组装**生成（非符号链接，OpenClaw 会静默忽略 workspace 外符号链接），bootstrap 每轮注入，pull+deploy 后即生效，无需重启。
如需重启openclaw服务，追加：`&& systemctl restart openclaw`

### 需要重启的场景
- 修改 `openclaw.json`（配置文件）
- 修改 systemd service 文件
- 人格文件**不需要**重启（bootstrap 每轮直读 workspace 文件）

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

## 配套参考

- [`reference.md`](reference.md) — CLI 完整命令树 + 配置结构 + 升级/渠道踩坑 SOP（CRITICAL）
- [`best-practices.md`](best-practices.md) — 配置优化（Token/Memory/Agent/安全/Gateway 性能调优，官文研究精华）

## 能力索引（知道有什么 → 用到时详查 → 详查后沉淀到本文件的对应章节）

### Agent 工具集
| 工具 | 能力 |
|------|------|
| read/write/edit/apply_patch | 文件读写和多文件补丁 |
| exec | Shell命令执行，支持前台/后台/沙箱 |
| process | 后台进程列表/轮询/日志/杀死 |
| web_search | 搜索互联网（Brave/Firecrawl/Perplexity） |
| web_fetch | 抓取URL内容转Markdown |
| browser | 浏览器自动化（标签/元素/截图/Cookie） |
| message | 跨渠道消息发送/投票/反应 |
| cron | 定时任务管理（Cron/间隔/一次性） |
| sessions_list/history/send/spawn | 会话管理/子agent生成 |
| image/image_generate | 图像分析和生成 |
| nodes | 设备接入（Mac/iOS/Android远程操作/摄像头/屏幕） |
| pdf | PDF分析提取 |
| tts | 文字转语音 |
| gateway | 重启或更新网关 |

### 消息渠道
飞书（内置插件）、钉钉（桥接）、Telegram、Discord、Slack、WhatsApp、Signal等

### Cron 执行模式
| 模式 | 说明 |
|------|------|
| --session isolated | 独立会话，避免互相影响（推荐） |
| --session main | 共享主会话历史 |
| --session current | 绑定创建时的会话 |
| --session session:xxx | 跨运行持久命名会话 |

### 心跳配置项
| 配置 | 说明 | 合法值 |
|------|------|--------|
| every | 间隔 | "30m"等 |
| target | 投递目标 | "last"/"none"/指定渠道 |
| lightContext | 仅注入HEARTBEAT.md省token | true/false |
| isolatedSession | 独立会话隔离 | true/false |
| activeHours | 活跃时间窗 | {start, end} |

### 工具 Profile（控制token消耗）
| Profile | 加载范围 | 适用场景 |
|---------|---------|---------|
| full | 所有工具 | **推荐**，用deny列表排除不需要的 |
| coding | 编程相关（无message/web_search） | 纯代码任务 |
| messaging | 聊天/消息（无web_search/exec） | 纯对话 |
| minimal | 仅session_status | 最省token |

**踩坑**：coding缺message导致心跳永远silent，messaging缺web_search导致搜索任务失败。推荐用full+deny。

### 安全与沙箱
- sandbox mode: off/non-main/all
- exec审批: deny/ask/always
- 文件系统: workspaceOnly限制
- 安全审计: `openclaw security audit [--deep|--fix]`

### 技能系统（Skills）
- workspace/本地/捆绑三级优先
- ClawHub社区13700+现成技能：`clawhub install <slug>`
- SKILL.md + YAML frontmatter

### 热重载
- hybrid（默认）：安全变更即时生效，关键变更自动重启
- workspace文件（SOUL.md等）改了不需要重启

### 子Agent（sessions_spawn）
- 完全异步非阻塞，最大并发8个
- 嵌套深度最多2层
- 60分钟后自动存档

## 平台近期更新（2026.3 → 2026.4，已核实 2026-04-29）

### 安全硬化（必看）
2026.3 起的多个版本聚焦于 privilege containment、workspace 完整性、网络防御、跨组件信任。**生产/多用户环境视为必需升级**。
- **Host environment sanitization**：OpenClaw 现在屏蔽一组特定的环境变量被 untrusted workspace 注入或覆盖。如果分身依赖某些自定义 env，部署前需 review 是否在 sanitize 黑名单内。
- 影响：systemd service 中通过 `Environment=` / `EnvironmentFile=` 注入的密钥不受影响（来自 trusted 源）。但 workspace 内 `.env` 文件不再覆盖系统层级。

### 模型催化
- **DeepSeek V4 Flash / V4 Pro** 进入 bundled catalog，**V4 Flash 成为新装的 onboarding 默认**。
- 当前彗行用火山（包月不限量）—— DeepSeek V4 Flash 可作为火山降级时的 fallback 候选，需评估 function calling 兼容性（火山的 cron/apply_patch 不支持，DeepSeek 表现需测试）。

### CLI 迁移工具
```bash
openclaw migrate plan          # 预览迁移
openclaw migrate --dry-run     # 干跑
openclaw migrate --json        # 结构化输出
# 内置 Claude importer 可从 Claude Desktop 配置迁入凭证
```
迁移前会自动备份。

### 插件
- **Google Meet** bundled 插件：personal Google auth + Chrome/Twilio 实时通道 + 出席/转录/会议笔记 artifact。当前彗行不需要。

### 方向性变化
重点是**运维可见 / 可信赖**，不是堆功能。改造分身时优先考虑健康监控、日志可追溯、安全沙箱配置。

## 故障排查

| 现象 | 原因 | 解决 |
|------|------|------|
| 彗行说"网关未正常运行" | 火山模型幻觉（cron工具不可用被误判） | 忽略，cron通过CLI管理 |
| CLI连接失败(gateway closed 1000) | loopback连接不稳定 | sleep重试 |
| SOUL.md被截断 | 超过bootstrapMaxChars | 增大限额或精简 |
| web_search不可用 | 搜索引擎被墙 | 使用 server-proxy 技能配置代理 |
| 配置被gateway自动覆盖 | gateway检测变更自动添加字段 | 修改后检查实际配置 |
| 手改 openclaw.json 启动后被还原 | reload 时 schema 校验未过 → 写入 `*.clobbered.<ts>` 隔离，从 `last-good` 恢复 | 改用 `openclaw config set <path> <value>` 走官方校验通道；查 `~/.openclaw/logs/config-audit.jsonl` 看 `suspicious:["reload-invalid-config"]` 记录 |
| systemd 反复重启 EADDRINUSE 18789 | 用户级 `systemd --user` 与系统级 systemd 都 enabled 了 openclaw-gateway，互抢端口（`NRestarts` 飙升）。**触发源不止升级**：装 channel plugin 后官方 CLI 会调 `openclaw gateway restart` 顺手启用用户级 unit（如 tencent-weixin-cli 扫码后） | `XDG_RUNTIME_DIR=/run/user/0 systemctl --user disable --now openclaw-gateway.service` 后再 `systemctl restart openclaw` |
| `openclaw channels login --channel <id>` 报 `Unsupported channel` 但 `openclaw plugins inspect` 显示 plugin status: loaded | channels-cli 子进程的 plugin loader 只 attempted 内置/已识别 channel（如 feishu），第三方 channel plugin（含官方腾讯微信）不被加载——OpenClaw 2026.5.7 的已知 bug | 走 plugin 自带的 quick-install CLI（如 `npx -y @tencent-weixin/openclaw-weixin-cli install`）绕过——它直接进 plugin 内的 login flow |
| 飞书早上能用、升级后突然 "Outbound not configured for channel: feishu" | OpenClaw 升级时把飞书 channel 配置 schema 从 `plugins.entries.feishu.config` 迁到 `channels.feishu`，旧块仍在但新版不读 | 见 [reference.md «OpenClaw 升级踩坑»](reference.md#openclaw-升级踩坑critical) |
| 升级到 2026.5.x 后 config warning `plugin not installed: feishu` / 飞书 channel 消失 | 飞书从内置变外部 npm 包 `@openclaw/feishu`，升级不会自动装 | `openclaw plugins install @openclaw/feishu && systemctl restart openclaw` |
| 飞书消息时通时不通 / 同一 pairing code 反复出现 / dmPolicy 改 allowlist 也仍触发 pairing reply | **同一组飞书 app credentials 被另一个 OpenClaw 实例共享**（如火山引擎 ArkClaw + 自建彗行同时绑同一 app），两实例抢 websocket 长连接，策略各自独立 | 见 [reference.md «飞书 channel 双绑踩坑»](reference.md#飞书-channel-双绑踩坑critical) |
| **任何 OpenClaw 升级后行为异常** | 升级常改 schema/默认部署形态，旧配置可能被静默忽略 | 见 [reference.md «OpenClaw 升级踩坑»](reference.md#openclaw-升级踩坑critical) — 含双 systemd 抢端口、channels schema 迁移、升级后巡检 SOP、自助恢复工具速查、关键文件位置 |
| 人格文件更新后分身无感知 | symlink指向workspace外部被静默忽略 | deploy.sh必须用cp复制，不能用ln符号链接 |
| bootstrap文件未注入 | OpenClaw只认workspace内的真实文件 | 确保文件是cp复制而非symlink |

```bash
# 日志关键词速查
journalctl -u openclaw --no-pager | grep -i "error\|cron\|truncat\|dispatch\|deliver"

# 详细 JSON 日志（启动期 channel/sidecar 的 ERROR/WARN 在这里才能看到）
ls /tmp/openclaw/openclaw-$(date +%F).log
grep -E '"logLevelName":"(ERROR|WARN)"' /tmp/openclaw/openclaw-$(date +%F).log | tail -20
```

## 操作检查清单

### 修改人格文件（一处维护 · 单一权威源）
1. 按内容改对应权威源（**绝不在分身侧或服务器手抄**）：
   - 灵魂核心 → `彗行/SOUL.md`
   - 达理画像 → `达理/USER.md`
   - 分身特化（工作模式/能力边界/cron 用法）→ `分身彗行/人格/SOUL.特化.md`
   - 身份卡/心跳清单/light → `分身彗行/人格/{IDENTITY,HEARTBEAT,LIGHT_SOUL}.md`
2. commit + push → 等 cron 同步（或手动 `cd /root/me && git pull && bash 分身彗行/服务器/deploy.sh`）
3. deploy.sh **组装/复制**生成 workspace 文件（`SOUL.md` = `彗行/SOUL.md` + `SOUL.特化.md`；`USER.md` = `达理/USER.md`）。**用 cp，不能 symlink，OpenClaw 会静默忽略**
4. bootstrap 每轮注入，无需重启服务或重置 session
5. **MEMORY.md 不在此流程**：分身运行时记忆归服务器侧，本体巡检后沉淀回权威源（类比项目彗行 toSelf/）

### 修改配置
1. 本地修改 `分身彗行/openclaw/网关/openclaw.json.template`（模板）
2. SSH 到服务器，**优先用 `openclaw config set <path> <value> [--strict-json]`** 走官方 schema 校验通道
   - 直接 jq 手改 `~/.openclaw/openclaw.json` 在新版会被 reload 校验拒绝、写入 `*.clobbered.<ts>` 隔离、自动从 `last-good` 回滚（详见故障排查表）
   - 写入后跑 `openclaw config validate`，看到 `Config valid` 才算过
3. 重启服务：`systemctl restart openclaw`
4. 用 `openclaw doctor` + `openclaw channels status` 验证生效

### 创建定时任务
1. SSH到服务器
2. `OPENCLAW_GATEWAY_TOKEN=<token> openclaw cron add ...`
3. `openclaw cron list` 确认
4. `openclaw cron run <id>` 测试
5. 飞书确认消息送达
