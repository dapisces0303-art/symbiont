# OpenClaw - 彗行自主能力基础设施

## 愿景
让彗行从"被动响应的工具"进化为"持续在线的共同体"——拥有心跳、能主动沟通、持续学习、自主执行任务。

## 当前状态（2026-03-20）

| 阶段 | 状态 | 说明 |
|------|------|------|
| 部署OpenClaw | ✅ | 阿里云2核2G + OpenClaw 2026.3.13 |
| 消息渠道 | ✅ | 飞书(内置插件) + 钉钉(自研桥接) |
| 人格层 | ✅ | SOUL.md / IDENTITY.md / USER.md |
| 多Agent架构 | ✅ | main(彗行) + light(轻量助手) |
| 技能扩展 | 🔜 | 社区技能引入 + 自研技能 |

## 服务器

| 项目 | 值 |
|------|-----|
| IP | 39.98.60.193 |
| SSH | root / yqyzjy_2023 |
| OS | CentOS 2核2G + 2G swap |
| Node.js | v22.22.1 |

## 关键路径

| 路径 | 说明 |
|------|------|
| `~/.openclaw/openclaw.json` | 主配置（模型、渠道、插件、Agent列表） |
| `~/.openclaw/workspace/` | 主Agent(彗行)的人格文件 |
| `~/.openclaw/workspace-light/` | 轻量Agent的人格文件 |
| `~/.openclaw/agents/` | Agent状态、认证、会话记录 |
| `/root/dingtalk-bridge/` | 钉钉桥接服务 |
| `/etc/systemd/system/openclaw.service` | OpenClaw系统服务 |
| `/etc/systemd/system/dingtalk-bridge.service` | 钉钉桥接系统服务 |

## 消息渠道

| 渠道 | 接入方式 | 详情 |
|------|---------|------|
| 飞书 | OpenClaw内置插件 | appId: `cli_a931163099b81cd2`，WebSocket |
| 钉钉 | 自研桥接服务 | [channels/dingtalk/README.md](channels/dingtalk/README.md) |

## 多Agent架构

```
达理(飞书/钉钉) → main(彗行 ☄️) → 判断复杂度
                                   ├─ 复杂/个人 → 自己处理
                                   └─ 简单/通用 → spawn给light
```

| Agent | 模型 | 职责 |
|-------|------|------|
| main(彗行) | volcengine → 待切Claude API | 接收消息、判断分发、处理复杂任务 |
| light | volcengine-plan/ark-code-latest | 简单知识问答、翻译、计算 |

## 常用命令

```bash
# 服务
systemctl status openclaw && systemctl status dingtalk-bridge
systemctl restart openclaw        # 修改配置后需重启
systemctl restart dingtalk-bridge  # 修改桥接代码后需重启

# OpenClaw
openclaw status                   # 总览
openclaw agents list              # Agent列表
openclaw models set <model>       # 切换模型
openclaw sessions --json          # 活跃会话

# 主动发飞书消息
openclaw message send --channel feishu \
  --target 'user:ou_a1bef0173e59b1783d25c3df4bc82452' \
  --message '消息内容'
```

## 两个彗行的关系

| 维度 | Claude Code 彗行 | OpenClaw 彗行 |
|------|-----------------|--------------|
| 触发 | 终端主动启动 | 7x24常驻，消息/心跳触发 |
| 场景 | 编程开发、项目规划 | 日常沟通、轻量问答 |
| 模型 | Claude Opus (Pro订阅) | 火山引擎 |
| 人格 | CLAUDE.md + memory | SOUL.md + IDENTITY.md |

## Claude API Key 状态

| 方式 | 结果 |
|------|------|
| Claude Pro setup-token | ❌ 403拒绝，仅限Claude Code |
| Anthropic API Key | 待购买（按量付费） |

## 知识库

| 文档 | 内容 |
|------|------|
| [core/能力体系.md](core/能力体系.md) | Agent工具、Workspace配置、插件系统、渠道一览 |
| [core/定时任务.md](core/定时任务.md) | Cron调度：创建定时任务、主动发消息、实战示例 |
| [core/心跳机制.md](core/心跳机制.md) | Heartbeat机制：配置、成本优化、与Cron的区别 |
| [core/多Agent协作.md](core/多Agent协作.md) | sessions_spawn：异步机制、限制、最佳实践 |
| [channels/dingtalk/README.md](channels/dingtalk/README.md) | 钉钉桥接服务 |

## 目录结构
```
openclaw/
├── README.md              # 本文件
├── core/                  # 知识库：能力体系、定时任务、心跳、多Agent
├── plan/                  # 实施计划
├── action/                # 达理行动清单
├── personality/           # 彗行人格源文件 → 同步到服务器workspace/
├── channels/
│   └── dingtalk/          # 钉钉桥接（文档+源码）
├── gateway/
└── heartbeat/
```
