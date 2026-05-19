# OpenClaw 配置优化最佳实践

> 来源：docs.openclaw.ai 官文研究（2026-03-22 整理）。原 `分身彗行/最佳实践.md` 精华并入本技能后已删除（git 可追溯）。
> **定位**：配置优化知识（Token/Memory/Agent/安全/性能）。与 [`reference.md`](reference.md)（CLI + 升级/渠道踩坑 SOP）互补。
> **注意**：`openclaw.json` 配置项以当前 OpenClaw 版本为准；下文模型名为示例，分身实际模型见 [`config.json`](config.json) `models`。配置冲突时以 reference.md 踩坑沉淀 + config.json 为准。

---

## 一、Token/成本优化（最重要）

### 1.1 消耗来源

每次对话 input tokens 来源：系统提示（AGENTS.md + SOUL.md + USER.md + MEMORY.md + 当日/昨日记忆）+ 工具定义（默认 `full` profile 加载所有工具）+ 技能提示（所有已加载 skills 的 SKILL.md）+ 会话历史。

### 1.2 工具 Profile（最直接有效）

`tools.profile` 控制加载哪些工具，每个未加载工具节省其定义 token：

| Profile | 含工具 | 场景 |
|---|---|---|
| `full` | 全部（默认） | 开发/全功能 |
| `coding` | 文件I/O、运行时、会话、内存、图像 | 编程 |
| `messaging` | 消息和会话管理 | 纯聊天/转发 |
| `minimal` | 仅 `session_status` | 最省 token |

```json5
{ "tools": { "profile": "messaging", "deny": ["browser", "image_generate"] } }
```

按提供商差异化：`tools.byProvider["<model>"].profile`。
工具组快捷方式（`group:*` 批量控制）：`group:fs` / `group:runtime` / `group:web` / `group:ui` / `group:sessions` / `group:automation`。

### 1.3 Bootstrap 文件大小限制

```json5
{ "agents": { "defaults": {
  "bootstrapMaxChars": 20000,       // 单文件上限（默认 20000）
  "bootstrapTotalMaxChars": 150000  // 总上限（默认 150000）
}}}
```

建议：`bootstrapMaxChars` 降到 5000-10000、`bootstrapTotalMaxChars` 降到 30000-50000；AGENTS/SOUL/USER 尽量精炼；空白文件自动跳过。

### 1.4 Compaction（上下文压缩）

- 自动：上下文接近窗口自动触发（`Auto-compaction complete`）
- 手动：`/compact [指令]`，如 `/compact 只保留决策和待办`
- 用便宜模型压缩：`agents.defaults.compaction.model`（+ `identifierPolicy: "strict"` 保留标识符）
- Memory Flush：压缩前提醒模型存盘防丢失，`compaction.memoryFlush.softThreshold: 4000`

### 1.5 Session Pruning（会话修剪）

每次 LLM 调用前移除内存中旧工具结果（不影响磁盘）：

```json5
{ "session": { "pruning": {
  "mode": "cache-ttl", "ttl": 300,
  "keepLastAssistants": 3,
  "softTrim": { "maxChars": 4000 }
}}}
```

软修剪保留首尾省略中间；硬清除整体占位；用户/助手消息不改；含图像的结果跳过。优势：减小 cacheWrite，复用新缓存。

### 1.6 Session Isolation

`session.dmScope`：`main`（默认，全 DM 共用，token 最大）/ `per-peer` / `per-channel-peer`（建议，避免无关历史累积）。

### 1.7 图像 Token

`agents.defaults.imageMaxDimensionPx: 1200`（默认，调低减 token）。

### 1.8 模型成本分级（模型名为示例）

`agents.defaults.model.primary` + `fallbacks`：复杂任务用最强、降级用中、最便宜兜底。

### 1.9 综合方案示例

日常聊天（目标 < 10000 input tokens）：`tools.profile: messaging` + 小模型 + `bootstrapMaxChars 5000` / `bootstrapTotalMaxChars 30000` + 便宜模型 compaction + `session.dmScope per-channel-peer` + pruning。
深度任务：`tools.profile: coding` + 主 Sonnet 级 + 便宜兜底。

---

## 二、Memory 系统

- 结构：`workspace/MEMORY.md`（长期记忆，仅私有会话加载）+ `workspace/memory/YYYY-MM-DD.md`（每日日志，仅追加，启动读今日+昨日）
- 原则：文件是唯一真相；持久内容写 MEMORY.md，运行时上下文写日志；"记住这个"就落盘；不存秘密
- Memory Search：`agents.defaults.memorySearch`，provider 自动序 local>openai>gemini>voyage>mistral；`provider: local` 免费（~0.6GB）；hybrid 检索 `vectorWeight 0.7 / textWeight 0.3`；工具 `memory_search`（语义，~700字符）/ `memory_get`（精确）
- 跨目录：`memorySearch.extraPaths`
- 共享：MEMORY.md 不在群组加载；每日日志是磁盘共享；不同 agent 不共享（workspace 隔离）

---

## 三、Agent 配置

- 工作区关键文件：`AGENTS.md`(操作指令) / `SOUL.md`(人格) / `USER.md`(用户上下文) / `IDENTITY.md`(名称角色emoji) / `TOOLS.md` / `HEARTBEAT.md` / `BOOT.md`，多数每次会话启动加载
- 多 Agent：`agents.list[]` + `bindings[]` 按 channel/account 路由；**不可在 agents 间重用 `agentDir`**（认证/会话冲突）
- Per-Agent 工具：`agents.list[].tools.allow/deny` + `sandbox`
- Agent 间协作：`tools.agentToAgent` 默认禁用，需显式 allow
- 子代理：`subagents` — `maxSpawnDepth`(1-5) / `maxChildrenPerAgent` / `maxConcurrent` / `runTimeoutSeconds` / `archiveAfterMinutes`
- Model Routing：设 `agents.defaults.models` 即成允许列表；各 agent 可覆盖；图像模型 `imageModel` 独立

---

## 四、技能系统（Skills）

- 结构：目录含 `SKILL.md`（frontmatter：name/description/requires.bins/requires.env/os）
- 加载优先级：工作区 `<workspace>/skills/` > 本地 `~/.openclaw/skills/` > 捆绑
- 社区技能：ClawHub（clawhub.com），`clawhub install <slug>` / `clawhub update --all`
- 额外目录：`skills.load.extraDirs` + `watch`
- Per-Skill：`skills.entries.<name>`（enabled/env/apiKey）+ `skills.allowBundled` 白名单
- 安全：第三方技能视为不可信代码，先读再装；env/apiKey 注入宿主进程；沙箱内需 `sandbox.docker.env`

---

## 五、安全与权限

- Exec 沙箱：`agents.defaults.sandbox` — `mode`(off/non-main/all) / `scope`(session/agent/shared) / `workspaceAccess`(none/ro/rw)
- Exec 审批：`tools.exec.security`(deny/ask) + `ask`(always)
- 文件系统：`tools.fs.workspaceOnly` + `tools.exec.applyPatch.workspaceOnly`
- **推荐安全基线**：

```json5
{ "tools": {
  "profile": "messaging",
  "deny": ["group:automation", "group:runtime", "group:fs", "sessions_spawn", "sessions_send"],
  "fs": { "workspaceOnly": true },
  "exec": { "security": "deny", "ask": "always" },
  "elevated": { "enabled": false }
}}
```

- 审计：`openclaw security audit [--deep|--fix]`

---

## 六、Gateway 性能（2 核 2G 场景）

- 基础：`gateway.port` / `bind: loopback` / `auth.mode: token`
- 连接稳定：`channelHealthCheckMinutes 5` / `channelStaleEventThresholdMinutes 30` / `channelMaxRestartsPerHour 10`
- 热重载：`gateway.configWatch: hybrid`（默认，安全变更即时、关键变更自动重启）；channels/agents/models/tools 多数免重启，仅 gateway server/discovery/plugins 需重启
- **2 核 2G 调优**：`tools.profile messaging|minimal` + 降 bootstrap 上限 + session pruning + 便宜模型 compaction + `subagents.maxConcurrent 2-3` + cron `maxConcurrentRuns` 限制 + 定期清旧 session/cron 日志

---

## 七、高级功能

- 浏览器自动化：独立隔离 profile（非个人浏览器），标签/元素/截图/PDF/Cookie/网络检查，远程支持 CDP/Browserless/Browserbase，高级需 Playwright
- 设备 Nodes：macOS/iOS/Android/headless 经 WebSocket 连网关 —— 画布、摄像头、屏录(≤60s)、定位、远程执行、Android 短信/通知/联系人；远程执行 `tools.exec.node` + `host: node`
- 图像/TTS：`agents.defaults.imageGenerationModel`
- Webhook：Hooks（`<workspace>/hooks/` 或 `~/.openclaw/hooks/`，内置 session-memory/bootstrap-extra-files/command-logger/boot-md）；外部 `hooks.token` + `hooks.endpoints`
- Cron：`cron.jobs[]`（schedule/task/maxConcurrentRuns）+ `cron.retention.hours`
- Model Failover：两阶段（同提供商轮换认证 → 切 fallback）；冷却指数退避（1m→5m→25m→1h 上限）；计费失败 5h 起翻倍至 24h 上限

---

## 八、落地优先级清单

> 原始研究的"立即/中期/长期"行动框架（针对当时的 56000 token 问题）已落地为本清单，作为调优时的参考顺序，非待办。

**降 token 优先做**：① `tools.profile: messaging` ② AGENTS/SOUL 控 2000 字符内 ③ `bootstrapMaxChars 5000` ④ `bootstrapTotalMaxChars 30000` ⑤ 启用 session pruning。

**中期**：model routing（日常小模型、复杂大模型）、本地嵌入 memory search、便宜模型 compaction、`skills.allowBundled` 白名单。

**长期能力**：浏览器自动化、Node 设备（Mac/手机做眼和手）、Sub-Agents、Webhook 外部触发。
