---
name: claude-best-practices
description: "Claude Code 配置体系最佳实践。当用户需要为项目搭建或优化 Claude Code 配置（CLAUDE.md、rules、skills、agents、memory、settings、hooks）时使用此技能。也适用于用户询问配置选型（该放 rules 还是 skills？）、context 管理优化、会话管理策略、反模式排查等场景。当用户提到"配置 Claude"、"优化 CLAUDE.md"、"配置体系"、"context 太长"、"规则放哪里"等问题时触发。"
---

# Claude Code 配置体系最佳实践

## 核心原则

**Claude 的 context window 是最重要的资源。** 加载的内容越精简、越相关，Claude 表现越好。

四层加载策略：
- **常驻 context**：CLAUDE.md — 每次会话必须知道的
- **条件加载**：rules/ — 编辑特定文件时触发
- **按需加载**：skills/ — 手动触发或 Claude 自动判断
- **隔离执行**：agents/ — 独立 context，不污染主对话

---

## 配置选型决策流程

```
这条规范/工作流是什么性质？
│
├─ 编辑特定类型文件时必须遵守的规范？
│  → Rules（加 paths 限定）
│  例：Java 编码规范、MQ 使用规范、数据库建表规约
│
├─ 特定场景下的可重复工作流？
│  → Skills
│  例：git 提交、新需求流程、Redis/MySQL 查询
│
├─ 需要大量读取文件、独立分析的任务？
│  → Agents（不污染主 context）
│  例：代码审查、接口测试、安全分析
│
└─ 每次会话都必须知道的核心信息？
   → CLAUDE.md
   例：构建命令、系统边界、核心架构规则
```

### Rules vs Skills vs Agents 快速对比

| | Rules | Skills | Agents |
|---|---|---|---|
| **触发方式** | 自动（文件匹配） | 按需（Claude 判断/手动调用） | 委托（显式请求） |
| **占用 context** | 主对话 | 主对话 | 独立 context |
| **能否限定文件范围** | 有 paths 字段 | 无 | 无 |
| **适合** | 编码规范、风格约束 | 工作流、工具操作 | 隔离的分析任务 |

---

## CLAUDE.md 编写原则

| 放 | 不放 |
|------|--------|
| Claude 无法从代码推断的构建命令 | Claude 读代码就能弄清的东西 |
| 与默认不同的核心架构规则 | 标准语言约定 |
| 系统边界和模块职责 | 详细 API 文档（改为链接） |
| 开发工作流程 | 经常变化的信息（用 memory） |
| 常见陷阱 | 长篇教程或解释 |

**大小控制：** 目标 < 200 行，越短遵守度越高。判断标准：*"删除这条，Claude 会犯错吗？不会就删。"*

超过 200 行时拆分到 rules 或用 `@path` 导入（启动时展开，支持递归最深 5 层）。

---

## 优先级规则

| 配置类型 | 优先级（高 → 低） | 说明 |
|---------|----------------|------|
| **CLAUDE.md** | 全部累积加载 | 不存在覆盖，冲突时更具体的优先 |
| **Rules** | 全部累积加载 | 同上，项目级比用户级更具体 |
| **Skills** | Managed > **User > Project** | 用户级覆盖项目级 |
| **Agents** | CLI > **Project > User** > Plugin | 项目级覆盖用户级 |
| **Settings** | Managed > CLI > **Local > Project > User** | Local 最常用的覆盖层 |
| **Hooks** | 全部合并执行 | 不存在覆盖，所有层级都会执行 |

关键：**Skills 和 Agents 的优先级方向是反的**。Skills 用户级 > 项目级；Agents 项目级 > 用户级。

---

## 会话管理

**原则：一个 session 一个主题。**

| 操作 | 适用场景 |
|------|---------|
| `/exit` + `claude` | 切换到不同主题 |
| `/clear` | 同主题内 context 太脏 |
| `claude --continue` | 继续上次工作 |
| `claude --resume` | 回到特定会话 |

**Context 管理技巧：** `/btw`（侧边提问不进历史）、`/compact`（手动压缩）、`Esc`（中途停止）、`Esc+Esc`（rewind 回退）、`Shift+Tab`（Plan Mode 只读分析）

---

## 常见反模式

| 反模式 | 修复 |
|--------|------|
| 厨房水槽会话（多主题混聊） | /exit 开新会话 |
| 反复改正（2次+失败方法污染 context） | /exit 重开，用更好的初始提示 |
| CLAUDE.md 过长（>200行被忽略） | 拆分到 rules/skills |
| 无限探索（不限范围读文件） | 用 subagent 或限定范围 |
| 全量加载规范 | 拆分到 rules（条件加载）和 skills（按需加载） |

---

## 详细参考

如需了解以下内容的完整说明，请阅读 [references/full-guide.md](references/full-guide.md)：

- 完整目录结构示例
- 七大配置类型详细对比
- Rules 的 paths 语法和符号链接共享
- Hooks 事件类型和配置示例
- 非交互模式和并行会话模式
- MCP Servers 和 Plugins
