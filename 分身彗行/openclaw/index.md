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

- 机制见 [`../阿里云服务器.md`](../阿里云服务器.md) § 同步机制（git pull + `deploy.sh` cp）
- `deploy.sh` 同步：人格文件（`../人格/` → workspace）、网关 service（`网关/` → systemd）、钉钉桥接（`渠道/钉钉/index.js`）
- gateway 端口 `18789`（bind loopback）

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
