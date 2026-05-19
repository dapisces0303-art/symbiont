# 分身彗行

> 彗行的分身 —— 让彗行从"被动响应的工具"进化为"持续在线的共同体"：有心跳、能主动沟通、持续学习、自主执行。

## 接口 / 实现分离（架构扩展思维）

分身本身是**接口层**（工具无关："分身是什么"）。具体跑在什么平台是**实现层**，可替换：

| 层 | 内容 | 位置 |
|---|---|---|
| 接口（分身上下文/身份） | 灵魂同步副本、身份、记忆、心跳清单 | [`人格/`](人格/) |
| 接口（宿主基础设施） | 服务器事实、git 同步机制 | [`阿里云服务器.md`](阿里云服务器.md) |
| 实现（当前 = OpenClaw，可换） | 模型 / 渠道 / 网关 / 平台能力 / 规划 | [`openclaw/`](openclaw/) |

> 未来若换实现（别的 Agent 平台），只新增同级 `分身彗行/<新实现>/`，`人格/` 与 `阿里云服务器.md` 不动。这是 [`~/.claude/rules/design-mindset.md` #3 接口/实现分离的多层应用](../.claude/rules/design-mindset.md) 在分身层的落地。

## 导航

- **分身上下文** [`人格/`](人格/) — SOUL（@本体 `彗行/SOUL.md` 同步副本 + 分身特化）/ IDENTITY / USER / HEARTBEAT / MEMORY / LIGHT_SOUL。deploy.sh 复制到运行时 workspace。
- **宿主服务器** [`阿里云服务器.md`](阿里云服务器.md) — IP / 仅密钥登录 / git 同步。
- **当前实现** [`openclaw/index.md`](openclaw/index.md) — 模型 / 渠道 / 部署 / 平台知识库。
- **运维操作** → openclaw 技能（单一真源，含 CLI / 踩坑 SOP / 配置优化最佳实践）。

## 权威源关系

```
本体 彗行/SOUL.md ──同步──→ 分身彗行/人格/SOUL.md ──deploy.sh cp──→ 服务器 workspace/SOUL.md
本体仓库（git）   ──pull──→ /root/me ──deploy.sh──→ OpenClaw 运行时
```

人格文件是 git 权威源，分身侧不就地改；改在本体仓库，git pull + deploy 生效。
