# 分身彗行

> 彗行的分身 —— 让彗行从"被动响应的工具"进化为"持续在线的共同体"：有心跳、能主动沟通、持续学习、自主执行。

## 接口 / 实现分离（架构扩展思维）

分身本身是**接口层**（工具无关："分身是什么"）。具体跑在什么平台是**实现层**，可替换：

| 层 | 内容 | 位置 |
|---|---|---|
| 接口（分身特化身份） | 分身特化灵魂段、身份卡、心跳清单、light agent | [`人格/`](人格/) |
| 接口（宿主基础设施） | 服务器事实、git 同步机制、部署脚本 | [`服务器/`](服务器/)（阿里云机器.md + deploy.sh） |
| 实现（当前 = OpenClaw，可换） | 模型 / 渠道 / 网关 / 平台能力 / 规划 / workspace 映射 | [`openclaw/`](openclaw/) |

> 未来若换实现（别的 Agent 平台），只新增同级 `分身彗行/<新实现>/`，`人格/` 与 `服务器/` 不动。这是 [`~/.claude/rules/design-mindset.md` #3 接口/实现分离的多层应用](../.claude/rules/design-mindset.md) 在分身层的落地。

## 导航

- **分身特化身份** [`人格/`](人格/) — `SOUL.特化.md`（仅分身特化段）/ `IDENTITY.md` / `HEARTBEAT.md` / `LIGHT_SOUL.md`。**不含 SOUL/USER/MEMORY 全量副本**（见下「一处维护」）。
- **宿主服务器** [`服务器/阿里云机器.md`](服务器/阿里云机器.md) — IP / 仅密钥登录 / git 同步；同目录 `deploy.sh` 部署脚本。
- **当前实现** [`openclaw/index.md`](openclaw/index.md) — 模型 / 渠道 / 部署 / **workspace 文件映射** / 平台知识库。
- **运维操作** → openclaw 技能（单一真源，含 CLI / 踩坑 SOP / 配置优化最佳实践）。

## 一处维护（单一权威源）

OpenClaw bootstrap 加载物理文件、不能 @ include，`deploy.sh` 在部署期**构建时组装**，结构上杜绝手抄漂移：

```
彗行/SOUL.md（本体核心·唯一权威源）┐
                                  ├─deploy.sh 组装→ 服务器 workspace/SOUL.md
分身彗行/人格/SOUL.特化.md（分身特化）┘
达理/USER.md（唯一权威源）──单源复制──→ 服务器 workspace/USER.md
本体仓库（git）──pull──→ /root/me ──deploy.sh──→ OpenClaw 运行时
```

- 改核心 → 改 `彗行/SOUL.md`；改分身特化 → 改 `人格/SOUL.特化.md`；改达理画像 → 改 `达理/USER.md`。**绝不在分身侧或服务器手抄/就地改。**
- **记忆反哺**：分身运行时记忆归分身（服务器侧），本仓库不维护 `人格/MEMORY.md`；本体巡检后值得沉淀的直接写回权威源——类比项目彗行 `toSelf/`，详见 [`openclaw/index.md`](openclaw/index.md) § 记忆反哺。
