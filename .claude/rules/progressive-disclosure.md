---
paths:
  - "**/CLAUDE.md"
  - "**/SKILL.md"
  - "**/SOUL.md"
  - "**/彗行灵魂.md"
  - "**/AGENTS.md"
  - "**/USER.md"
  - "**/IDENTITY.md"
  - "**/HEARTBEAT.md"
  - "**/MEMORY.md"
  - ".claude/rules/**"
---

# 渐进披露 — 跨会话上下文写入规则

正在编辑的文件属于**每次会话必加载层**。token 不免费，写入前严格自检。

## 自检三问

1. **每次会话都需要这条信息吗？** 不是 → 不写到这里
2. **能不能用「一行索引 + 链接」替代展开？** 能 → 用索引版本
3. **是不是某个低频场景的细节展开？** 是 → 拆到按需加载文件

## 分层

| 层级 | 文件 | 写入预算 |
|------|------|---------|
| 必加载（每次会话都注入） | CLAUDE.md / SKILL.md 主体 / 彗行灵魂.md / AGENTS.md / MEMORY.md / rules | 紧凑、原则级、高频 |
| 按需加载（点击链接才读） | reference.md / 子文档 / 外链 | 可详尽、可包含完整脚本/源码分析/排障 SOP |

## 落地模式

发现某段内容不该在必加载层时：

1. 把详细内容搬到同目录 `reference.md`（或合适的子文档）
2. 必加载层只保留「症状 / 原因 / 指针」一行索引
3. 用 markdown 链接连通：`见 [reference.md «xxx»](reference.md#anchor)`

## 反例 / 正例

- ❌ SKILL.md 故障表里写完整修复脚本和源码分析
- ✅ SKILL.md 故障表「症状 / 原因 / 指针 → reference.md」，详细修复在 reference.md
- ❌ 灵魂.md 堆操作工艺规范
- ✅ 灵魂.md 只承载价值观与思维方式，操作落地在 rules
