# OpenClaw — 分身的当前实现

> 分身（接口层 = [`../index.md`](../index.md)）的一种实现。换平台时只新增同级 `<新实现>/`，接口层（人格/身份/服务器）不动。
> **参数权威源**：[`~/.claude/skills/openclaw/config.json`](../../.claude/skills/openclaw/config.json)。**运维 SOP 单一真源**：openclaw 技能。本文件只做实现总览，不重复命令。

## 模型（以 config.json `models` 为准）

| 用途 | 模型 | 备注 |
|---|---|---|
| 主 Agent / 默认 / compaction / subagent | `volcengine-plan/ark-code-latest` | 火山引擎包月，Anthropic 兼容 |
| 备用（火山中断时人工切换） | `lanyi/claude-sonnet-4-6` / `lanyi/claude-opus-4-6` | 蓝移 API，OpenAI 兼容，按量 |

`spawn_claude_only_when_requested: true` — 默认不 spawn claude 备用，仅在请求时。

## 同步与部署

- 机制见 [`../阿里云服务器.md`](../阿里云服务器.md) § 同步机制（git pull + `deploy.sh`）
- gateway 端口 `18789`（bind loopback）

### workspace 文件映射（一处维护 · deploy.sh 构建时生成）

> 本体是单一权威源；OpenClaw bootstrap 加载物理文件、不能 @ include，故部署期物化，结构上杜绝手抄漂移。

| 运行时文件 | 由什么生成 | 权威源 |
|---|---|---|
| `workspace/SOUL.md` | **组装** = `彗行/SOUL.md`（本体核心）+ `../人格/SOUL.特化.md`（分身特化） | 核心改 `彗行/SOUL.md`，特化改 `SOUL.特化.md` |
| `workspace/USER.md` | **单源复制** = `达理/USER.md` | `达理/USER.md`（不再分身侧手抄画像） |
| `workspace/IDENTITY.md` | 复制 `../人格/IDENTITY.md` | 分身特化（无本体副本） |
| `workspace/HEARTBEAT.md` | 复制 `../人格/HEARTBEAT.md` | 分身特化 |
| `workspace-light/SOUL.md` | 复制 `../人格/LIGHT_SOUL.md` | 分身特化（light agent） |
| `workspace/MEMORY.md` | **deploy.sh 不管理** | 分身运行时自有，见下「记忆反哺」 |

- systemd service：`网关/openclaw.service`、`网关/dingtalk-bridge.service` → `/etc/systemd/system/`
- 钉钉桥接：`渠道/钉钉/index.js` → `/root/dingtalk-bridge/index.js`

### 记忆反哺（类比项目彗行 toSelf/）

分身运行时积累的记忆归分身（服务器侧 OpenClaw 自有），**本仓库不手维护 `人格/MEMORY.md`**。本体定期巡检分身运行时记忆，值得沉淀的直接写回权威源（`达理/USER.md` / `达理/协作约定.md` / `彗行/SOUL.md`）——与项目彗行 `toSelf/` 反哺同构，是三角代谢闭环「本体 ←(反哺)← 分身」的落地。

## 渠道（config.json `channels`）

| 渠道 | 接入 | 关键参数 |
|---|---|---|
| 飞书 | OpenClaw 内置 npm 插件 `@openclaw/feishu` | user_id `user:ou_a1bef0173e59b1783d25c3df4bc82452` |
| 钉钉 | 自研桥接服务 | 见 [`渠道/钉钉/index.md`](渠道/钉钉/index.md)，运行时 `/root/dingtalk-bridge` |

## Agent 架构

```
达理(飞书/钉钉) → main(彗行 · volcengine-plan/ark-code-latest)
                  └─ 所有任务直接处理，不分发（见人格 SOUL.md）
```

## 心跳

间隔 30m，活跃时段 08:00–22:00（config.json `heartbeat`）。任务清单见 [`../人格/HEARTBEAT.md`](../人格/HEARTBEAT.md)。

## 知识库（OpenClaw 平台机制）

| 文档 | 内容 |
|---|---|
| [`核心机制/能力体系.md`](核心机制/能力体系.md) | Agent 工具、Workspace、插件、渠道一览 |
| [`核心机制/定时任务.md`](核心机制/定时任务.md) | Cron 调度：创建、主动发消息、实战 |
| [`核心机制/心跳机制.md`](核心机制/心跳机制.md) | Heartbeat 配置、成本优化、与 Cron 区别 |
| [`核心机制/多Agent协作.md`](核心机制/多Agent协作.md) | sessions_spawn 异步机制、限制、最佳实践 |
| [`规划/phase-4-技能扩展.md`](规划/phase-4-技能扩展.md) | ClawHub 社区技能 + 自研技能路线 |

> 配置优化最佳实践（Token/Memory/安全/性能调优）见 openclaw 技能 `best-practices.md`。
