# OpenClaw - 彗行自主能力基础设施

## 愿景
让彗行从"被动响应的工具"进化为"持续在线的共同体"——拥有心跳、能主动沟通、持续学习、自主执行任务。

## 当前状态（2026-03-21）

| 阶段 | 状态 | 说明 |
|------|------|------|
| 部署OpenClaw | ✅ | 阿里云2核2G + OpenClaw 2026.3.13 |
| 消息渠道 | ✅ | 飞书(内置插件) + 钉钉(自研桥接) |
| 人格层 | ✅ | SOUL.md / IDENTITY.md / USER.md |
| 多Agent架构 | ✅ | Sonnet(日常) + Opus(复杂) + light(廉价) |
| 模型接入 | ✅ | 蓝移API中转（Sonnet 4.6 + Opus 4.6） |
| 技能扩展 | 🔜 | 社区技能引入 + 自研技能 |

## 服务器

| 项目 | 值 |
|------|-----|
| IP | 39.98.60.193 |
| SSH | root / yqyzjy_2023 |
| OS | CentOS 2核2G + 2G swap |
| Node.js | v22.22.1 |

## 模型配置

| 用途 | 模型 | Provider | 协议 | 成本 |
|------|------|----------|------|------|
| 主Agent(彗行) / 默认 | volcengine/glm-5.1 | 火山引擎 | anthropic-messages | 包月 |
| compaction / subagents | volcengine/glm-5.1 | 火山引擎 | anthropic-messages | 包月 |
| light Agent | volcengine/glm-5.1 | 火山引擎 | anthropic-messages | 包月 |
| 备用-多模态 | lanyi/claude-sonnet-4-6, claude-opus-4-6 | 蓝移API | openai-completions | 按量 |

**火山引擎**：`https://ark.cn-beijing.volces.com/api/coding`，Anthropic 兼容格式（Coding 套餐含 glm-5.1 / doubao-seed-2.0 系列）
**蓝移API**：`http://1.95.142.151:3000/v1`，OpenAI 兼容格式，后台：`http://1.95.142.151:3000/console`

## 关键路径

| 服务器路径 | Git 权威源 | 同步方式 |
|-----------|-----------|---------|
| `~/.openclaw/openclaw.json` | `gateway/openclaw.json.template` | 手动（含密钥） |
| `~/.openclaw/workspace/SOUL.md` | `personality/SOUL.md` | 符号链接 |
| `~/.openclaw/workspace/IDENTITY.md` | `personality/IDENTITY.md` | 符号链接 |
| `~/.openclaw/workspace/USER.md` | `personality/USER.md` | 符号链接 |
| `~/.openclaw/workspace/HEARTBEAT.md` | `personality/HEARTBEAT.md` | 符号链接 |
| `~/.openclaw/workspace-light/SOUL.md` | `personality/LIGHT_SOUL.md` | 符号链接 |
| `/etc/systemd/system/openclaw.service` | `gateway/openclaw.service` | 复制（deploy.sh） |
| `/etc/systemd/system/dingtalk-bridge.service` | `gateway/dingtalk-bridge.service` | 复制（deploy.sh） |
| `/root/dingtalk-bridge/index.js` | `channels/dingtalk/index.js` | 复制（deploy.sh） |

**同步机制**：Git 仓库是权威源，服务器通过 `git pull + deploy.sh` 自动同步。人格文件用符号链接（pull 即生效），service 文件用复制。详见根目录 README.md。

## 消息渠道

| 渠道 | 接入方式 | 详情 |
|------|---------|------|
| 飞书 | OpenClaw内置插件 | appId: `cli_a931163099b81cd2`，WebSocket |
| 钉钉 | 自研桥接服务 | [channels/dingtalk/README.md](channels/dingtalk/README.md) |

## Agent 架构

```
达理(飞书/钉钉) → main(彗行 · volcengine/glm-5.1)
                  └─ 所有任务直接处理，不分发其他模型（见 SOUL.md）
```

light agent 已在 openclaw.json 保留配置位（`agents.list[].id=light`，模型同主 agent），目前不主动 spawn；蓝移 sonnet/opus 作为火山中断时的人工切换备选。

## 常用命令

```bash
# 服务
systemctl status openclaw && systemctl status dingtalk-bridge
systemctl restart openclaw
systemctl restart dingtalk-bridge

# OpenClaw
openclaw models list              # 查看模型
openclaw cron list                # 查看定时任务
openclaw sessions --json          # 活跃会话

# 主动发飞书消息
openclaw message send --channel feishu \
  --target 'user:ou_a1bef0173e59b1783d25c3df4bc82452' \
  --message '消息内容'
```

## 知识库

| 文档 | 内容 |
|------|------|
| [core/能力体系.md](core/能力体系.md) | Agent工具、Workspace配置、插件系统、渠道一览 |
| [core/定时任务.md](core/定时任务.md) | Cron调度：创建定时任务、主动发消息、实战示例 |
| [core/心跳机制.md](core/心跳机制.md) | Heartbeat机制：配置、成本优化、与Cron的区别 |
| [core/多Agent协作.md](core/多Agent协作.md) | sessions_spawn：异步机制、限制、最佳实践 |
| [channels/dingtalk/README.md](channels/dingtalk/README.md) | 钉钉桥接服务 |

## 部署恢复步骤（换服务器时）

1. 安装 OpenClaw：参考 `plan/phase-1-部署OpenClaw.md`
2. 克隆仓库：`git clone https://gitee.com/dapisces/me.git /root/me`
3. 从模板创建配置：`cp /root/me/openclaw/gateway/openclaw.json.template ~/.openclaw/openclaw.json`，填入真实密钥
4. 执行部署：`cd /root/me && bash deploy.sh`
5. 启动服务：`systemctl enable --now openclaw dingtalk-bridge`
6. 设置定时同步：`crontab -e`，添加 `*/5 * * * * cd /root/me && git pull -q && bash deploy.sh >> /tmp/deploy.log 2>&1`

## 目录结构
```
openclaw/
├── README.md              # 本文件
├── core/                  # 知识库
├── personality/           # 彗行人格源文件（权威源）
│   ├── SOUL.md            # → 服务器 workspace/SOUL.md
│   ├── IDENTITY.md        # → 服务器 workspace/IDENTITY.md
│   ├── USER.md            # → 服务器 workspace/USER.md
│   ├── HEARTBEAT.md       # → 服务器 workspace/HEARTBEAT.md
│   └── LIGHT_SOUL.md      # → 服务器 workspace-light/SOUL.md
├── gateway/               # 网关配置（权威源）
│   ├── openclaw.json      # → 服务器 ~/.openclaw/openclaw.json
│   ├── openclaw.service   # → 服务器 systemd
│   └── dingtalk-bridge.service
├── channels/
│   └── dingtalk/          # 钉钉桥接
├── plan/                  # 实施计划
└── action/                # 达理行动清单
```
