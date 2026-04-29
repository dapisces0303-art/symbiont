---
name: claudecode
description: "Claude Code 完整操作技能。涵盖配置体系（CLAUDE.md/rules/skills/agents/memory/hooks/settings）、context管理、MCP服务器、IDE集成、Agent/Subagent系统、会话管理、快捷键、权限配置等所有功能。当涉及Claude Code的配置、优化、使用问题时触发。"
---

# Claude Code 完整操作技能

## 核心原则

**Context window 是最重要的资源。** 四层加载策略：
- **常驻**：CLAUDE.md — 每次会话必加载（<200行）
- **条件**：rules/ — 编辑匹配文件时加载
- **按需**：skills/ — 触发时加载
- **隔离**：agents/ — 独立context

## 配置选型

```
编辑特定文件时必须遵守？ → Rules（加paths限定）
特定场景可重复工作流？   → Skills
大量读取文件独立分析？   → Agents（不污染主context）
每次会话必须知道的？     → CLAUDE.md
自动化生命周期事件？     → Hooks
工具权限控制？           → Settings permissions
外部工具接入？           → MCP Servers
```

## Skills 技能配置详解

### SKILL.md Frontmatter 配置项

| 配置 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `name` | string (max 64字符) | 目录名 | 技能标识，同时作为 `/slash-command` 名称，仅小写字母、数字、连字符 |
| `description` | string (max 200字符) | 正文第一段 | Claude据此判断是否自动触发，同时作为摘要加载到系统提示 |
| `disable-model-invocation` | boolean | false | **设为true后描述从系统提示中完全移除**，Claude无法自动触发，仅用户手动 `/name` 调用 |
| `user-invocable` | boolean | true | 控制是否出现在用户 `/` 菜单。设为false后用户看不到，但Claude仍可自动触发 |
| `allowed-tools` | CSV string | 无 | 技能激活时Claude可免授权使用的工具白名单 |
| `model` | string | 继承会话 | 技能激活时使用的模型 |
| `effort` | string | 继承会话 | 努力级别：low/medium/high/max |
| `context` | string | 无 | 设为 `fork` 时在隔离子代理中运行 |
| `agent` | string | general-purpose | context:fork时使用的子代理类型 |
| `paths` | string/list | 无 | Glob模式，限制仅操作匹配文件时才自动激活 |
| `argument-hint` | string | 无 | 自动补全时显示的参数提示，如 `[issue-number]` |

### 关键行为矩阵

| 配置 | 描述进系统提示？ | Claude自动触发？ | 用户手动触发？ |
|------|:---:|:---:|:---:|
| 默认（无配置） | 是 | 是 | 是 |
| `disable-model-invocation: true` | **否** | 否 | 是 |
| `user-invocable: false` | 是 | 是 | **否** |

### Context 预算
- 所有技能描述总量上限为 context window 的 **2%**（回退值 16,000 字符）
- 超出时部分技能被静默排除
- 可通过 `SLASH_COMMAND_TOOL_CHAR_BUDGET` 环境变量覆盖
- `/context` 命令可查看警告

### 注意事项
- frontmatter 字段名用**连字符**（`user-invocable`），不是下划线
- `disable-model-invocation: true` 是唯一能从系统提示中移除描述的配置
- 已知bug(#26251)：用户手动调用时模型可能错误拒绝执行

## 配置文件位置

### 项目级（.claude/目录）
```
.claude/
├── CLAUDE.md              # 项目指令（常驻）
├── settings.json          # 项目设置（提交git）
├── settings.local.json    # 本地设置（gitignored）
├── rules/                 # 条件加载规则
│   └── java-style.md      # 支持paths: glob匹配
├── skills/                # 按需技能
│   └── myskill/SKILL.md
├── agents/                # 子代理定义
│   └── reviewer.md
├── memory/                # 自动记忆
│   └── MEMORY.md          # 索引（前200行加载）
└── plans/                 # Plan Mode存储
```

### 全局级
```
~/.claude/
├── CLAUDE.md              # 全局指令
├── settings.json          # 全局设置
├── agents/                # 全局子代理
├── rules/                 # 全局规则
├── memory/                # 自动记忆
└── keybindings.json       # 快捷键
```

### MCP配置
```
.mcp.json                  # 项目级MCP（提交git）
~/.claude.json              # 全局MCP（mcpServers字段）
```

## 优先级规则

| 类型 | 优先级（高→低） |
|------|---------------|
| Settings | Managed > CLI > Local > Project > User |
| Skills | Managed > **User > Project** |
| Agents | CLI > **Project > User** > Plugin |
| Hooks | 全部合并执行 |
| CLAUDE.md | 全部累积加载 |

**注意：Skills和Agents优先级方向相反**

## Settings.json 关键配置

```json
{
  "permissions": {
    "allow": [
      "Bash(npm run *)",       // 通配符Bash
      "Bash(git *)",
      "Read(/src/**)",         // 路径glob
      "Edit(src/**/*.ts)",
      "WebFetch(domain:github.com)",
      "mcp__github__*"         // MCP工具
    ],
    "deny": ["Bash(rm -rf)", "Read(.env)"]
  },
  "env": { "KEY": "value" },
  "hooks": { /* 见下方 */ },
  "model": "opus",
  "defaultMode": "default"  // default|acceptEdits|plan|dontAsk|bypassPermissions
}
```

### 权限语法速查
```
Bash(npm run *)           # 通配符命令
Read(./.env)              # 相对cwd
Read(/src/**)             # 相对项目根
Read(~/.ssh/config)       # 相对home
Read(//absolute/path)     # 绝对路径（双斜杠）
WebFetch(domain:*.example.com)
mcp__server__tool         # MCP工具权限
Agent(Explore)            # Subagent权限
```

## Hooks 系统

### 事件类型（共29种，常用速览）
| 事件 | 触发时机 | 可阻止 |
|------|---------|--------|
| SessionStart | 会话开始/恢复 | ✗ |
| UserPromptSubmit | 用户提交前 | ✓ |
| PreToolUse | 工具执行前 | ✓ |
| PostToolUse | 工具成功后 | ✓ |
| PostToolUseFailure | 工具失败后（block 可截断错误） | ✓ |
| PermissionRequest | 权限对话出现 | ✓ |
| PermissionDenied | auto 模式拒绝时（可让模型 retry） | ✗ |
| PreCompact / PostCompact | 上下文压缩前后（PreCompact 可阻止） | ✓/✗ |
| CwdChanged | 工作目录变化 | ✗ |
| FileChanged | 监视文件变化（matcher 用字面文件名） | ✗ |
| Stop | Claude 停止响应 | ✓ |
| SubagentStop / TeammateIdle | 子代理或队友完成/空闲 | ✓ |

完整 29 种事件 + `if` 条件字段语法见下文"能力索引"段落。

### 配置格式
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": ".claude/hooks/validate.sh",
        "timeout": 30
      }]
    }],
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "jq -r '.tool_input.file_path' | xargs prettier --write"
      }]
    }]
  }
}
```

### Hook脚本规范
- **stdin**：JSON（含session_id, tool_name, tool_input等）
- **exit 0**：继续执行，解析stdout JSON
- **exit 2**：阻止操作，stderr变成Claude反馈
- **其他exit**：记录错误但继续

### Hook类型
| 类型 | 用途 |
|------|------|
| command | Shell脚本（最常用） |
| http | POST到远程端点 |
| prompt | 单轮Claude评估（默认Haiku） |
| agent | 子Agent多步验证 |

## MCP 服务器配置

### .mcp.json 格式
```json
{
  "mcpServers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/"
    },
    "custom-tool": {
      "type": "stdio",
      "command": "/path/to/server",
      "args": ["--port", "8080"],
      "env": { "API_KEY": "xxx" }
    },
    "remote-api": {
      "type": "sse",
      "url": "https://api.example.com/sse",
      "headers": { "Authorization": "Bearer ${TOKEN}" }
    }
  }
}
```

### MCP管理命令
```bash
claude mcp add --transport stdio my-tool /path/to/server
claude mcp add --transport http my-api https://api.example.com/mcp
claude mcp list
/mcp          # 查看MCP状态和context成本
```

## Agent/Subagent 系统

### 内置Subagent类型
| 类型 | 模型 | 工具 | 用途 |
|------|------|------|------|
| general-purpose | 继承 | 全部 | 复杂多步任务 |
| Explore | Haiku | 只读 | 搜索分析 |
| Plan | 继承 | 只读 | 规划研究 |
| claude-code-guide | Haiku | 内部 | Claude Code文档 |

### 自定义Agent定义（.claude/agents/reviewer.md）
```markdown
---
name: reviewer
description: 代码审查
tools: Read, Grep, Glob
model: sonnet
permissionMode: acceptEdits
maxTurns: 10
isolation: worktree
---
审查代码质量和安全性...
```

### Agent关键参数
| 参数 | 说明 |
|------|------|
| model | sonnet/opus/haiku/inherit |
| permissionMode | default/acceptEdits/plan/dontAsk |
| tools | 白名单CSV |
| disallowedTools | 黑名单CSV |
| maxTurns | 最大agentic轮次 |
| isolation | worktree（git隔离） |
| background | true（后台运行） |
| skills | 预加载的技能（不继承父级，需显式列出） |
| memory | user/project/local（持久记忆范围） |
| effort | low/medium/high/max |
| initialPrompt | --agent模式下自动提交的首轮prompt |

## Agent Teams（实验性，多实例协作）

**启用**：`settings.json` 中设 `"env": { "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1" }`

### 与 Subagents 的区别
| | Subagents | Agent Teams |
|---|-----------|-------------|
| 上下文 | 独立，结果返回调用者 | 完全独立 |
| 通信 | 只能向主agent汇报 | 队友间可直接互发消息 |
| 协调 | 主agent管理所有工作 | 共享任务列表+自协调 |
| Token成本 | 低（结果摘要回传） | 高（每个队友独立实例） |
| 适合 | 聚焦任务，只需结果 | 需要讨论、挑战、协作的复杂工作 |

### 架构
| 组件 | 职责 |
|------|------|
| Team Lead | 创建团队、派生队友、协调工作的主会话 |
| Teammates | 独立的 Claude Code 实例 |
| Task List | 共享任务列表（pending→in progress→completed，支持依赖） |
| Mailbox | 智能体间通信系统 |

存储：`~/.claude/teams/{name}/config.json` + `~/.claude/tasks/{name}/`

### 显示模式
- **in-process**（默认）：所有队友在主终端内，Shift+Up/Down 切换
- **split panes**：每个队友独立窗格（需 tmux 或 iTerm2）
- 配置：`~/.claude.json` 中 `"teammateMode": "in-process"` 或 CLI `--teammate-mode`

### 关键操作
- 自然语言描述任务和团队结构即可创建
- Shift+Down 切换队友，Enter 查看会话，Escape 中断当前轮次
- Ctrl+T 查看任务列表
- Shift+Tab 启用 Delegate Mode（Lead 只调度不写码）
- 可要求队友先制定计划等 Lead 审批后再执行
- 始终由 Lead 执行 `Clean up the team`

### 最佳使用场景
- 多维度审查（安全/性能/测试覆盖同时进行）
- 并行开发独立模块
- 竞争假设调试（多理论并行验证+互相挑战）
- 跨层协调（前端/后端/测试分工）
- **不适合**：顺序任务、同文件编辑、高依赖工作

### 限制
- 实验性功能，默认关闭
- /resume 不能恢复 in-process 队友
- 一个会话只管一个团队，不支持嵌套
- Lead 不可转移
- VS Code集成终端、Windows Terminal、Ghostty 不支持 split pane

## 会话管理

### 核心命令
```bash
claude                    # 新会话
claude -n "task-name"     # 命名新会话
claude -c                 # 继续最近会话
claude -r "name"          # 按名恢复
claude -r                 # 交互式选择
claude -w feature         # Worktree隔离
```

### 斜杠命令速查（已对齐 v2.1.123）
| 命令 | 功能 |
|------|------|
| /resume, /continue | 恢复会话 |
| /rename <name> | 重命名会话 |
| /clear, /reset | 清除历史 |
| /compact [focus] | 压缩context |
| /recap | 回到会话时显示离开期间发生了什么（v2.1.108+） |
| /context | 查看context使用 |
| /usage | token+成本统计（合并旧 /cost+/stats，v2.1.118+） |
| /config | 设置界面 |
| /memory | 编辑记忆 |
| /mcp | MCP管理 |
| /hooks | 查看hooks |
| /agents | 管理subagent |
| /skills | 查看可用 skills（v2.1.121+ 支持 type-to-filter 搜索） |
| /plan | 进入计划模式 |
| /diff | 交互式diff |
| /model [name] | 切换模型 |
| /effort [low\|medium\|high\|xhigh\|max] | 努力级别滑块（v2.1.111+） |
| /tui [fullscreen] | 切换全屏无闪烁渲染（v2.1.110+） |
| /focus | 切换 focus 视图（仅显示 prompt+工具摘要+回复） |
| /theme | 选/编辑主题（v2.1.114+ 支持 custom themes） |
| /fast | 切换快速模式（Opus 4.6） |
| /export [file] | 导出会话 |
| /powerup | 交互式新功能演示（v2.1.90+） |
| /ultrareview [PR#] | 云端多 agent 并行代码审查（v2.1.111+ public preview） |
| /security-review | 当前分支待提交变更的安全审查 |
| /team-onboarding | 把当前 Claude Code 用法打包成 teammate 引导（v2.1.101+） |
| /autofix-pr | 终端开关 PR 自动修复（v2.1.92+ 区间） |
| /less-permission-prompts | 扫描历史生成权限白名单（v2.1.111+） |

## CLI 完整参数

### 常用标志
```bash
--model opus              # 模型选择
--permission-mode plan    # 权限模式
--effort high             # 努力级别
--max-turns 5             # 最大轮次
--max-budget-usd 5.00     # 花费限制
--system-prompt "..."     # 自定义系统提示
--system-prompt-file ./f  # 从文件加载
--tools "Bash,Read"       # 限制工具
--mcp-config ./mcp.json   # MCP配置
--bare                    # 最小模式
--debug "api,hooks"       # 调试日志
-p "query"                # 打印模式（非交互）
```

### 管道使用
```bash
cat file.js | claude -p "find bugs"
git diff | claude -p "review" > review.txt
claude -p "query" --output-format json | jq .
```

## 快捷键

### 默认快捷键
| 快捷键 | 功能 |
|--------|------|
| Enter | 提交消息 |
| Escape | 取消/Vim模式切换 |
| Shift+Tab | 循环权限模式 |
| Cmd/Meta+P | 模型选择器 |
| Cmd/Meta+T | 切换扩展思考 |
| Ctrl+G | 外部编辑器打开 |
| Ctrl+S | 存储当前提示 |
| Ctrl+V | 粘贴图片 |
| Ctrl+C | 中断（不可重绑） |
| Ctrl+D | 退出（不可重绑） |

### 自定义（~/.claude/keybindings.json）
```json
{
  "bindings": [{
    "context": "Chat",
    "bindings": {
      "ctrl+k ctrl+s": "chat:submit",
      "ctrl+u": null
    }
  }]
}
```

## IDE 集成

### VS Code
| 快捷键 | 功能 |
|--------|------|
| Cmd/Ctrl+Esc | 切换编辑器/Claude焦点 |
| Option/Alt+K | 插入@-mention引用 |
| Shift+Enter | 多行输入 |

### JetBrains（IntelliJ等）
- 插件：Marketplace搜索"Claude Code"
- 快捷键：`Cmd+Esc`打开Claude
- `Cmd+Option+K`插入文件引用
- 需在Settings→Terminal中取消"Move focus to editor with Escape"

## Memory 系统

### 类型
| 类型 | 用途 | 保存时机 |
|------|------|---------|
| user | 用户画像/偏好 | 学到用户信息时 |
| feedback | 行为纠正/确认 | 用户纠正或确认时 |
| project | 项目动态/决策 | 学到项目信息时 |
| reference | 外部资源指向 | 发现外部资源时 |

### 内部机制
- **MEMORY.md 是索引**：前200行每次加载，作为召回入口
- **相关性检索**：不是全量加载所有记忆文件，而是根据当前对话的相关性按需召回
- **时间衰减**：旧记忆在检索时权重会降低；超过 `cleanupPeriodDays`（默认30天）的记忆会被自动清理
- **团队记忆**：Agent Teams 模式下有独立的团队共享记忆路径，与个人记忆分开
- 每个记忆是独立md文件，有frontmatter（name/description/type必填）

### 管理
```bash
/memory              # 打开记忆编辑器
```

## 官方内置技能（Bundled Skills，已核实 2026-04-29）

以下是 Claude Code 当前会话实际可见的内置技能（系统加载时自动列出）。每次会话注入的 system reminder 是真实来源，下表反映 2.1.123 的现状：

| 技能名 | 用途 |
|--------|------|
| init | 为代码库初始化 CLAUDE.md（带文档扫描） |
| review | 审查一个 pull request |
| security-review | 对当前分支待提交变更做安全审查 |
| simplify | 审查代码冗余并重构简化 |
| update-config | 自然语言配置 settings.json / hooks / permissions |
| keybindings-help | 自定义快捷键 `~/.claude/keybindings.json` |
| fewer-permission-prompts | 扫描历史并生成 settings.json 白名单 |
| loop | 会话内循环执行命令（支持 self-paced 模式） |
| schedule | 云端定时 routines（关机也能跑） |
| claude-api | Anthropic API / SDK 开发与版本迁移 |
| skill-creator | 创建/优化技能、运行评估、基准测试 |

**核实方法**：每次会话开始时系统会通过 `<system-reminder>` 注入当前可用 skills 列表，以那份为准。本表仅供方向性参考，不要作为权威源。

## 能力索引（知道有什么 → 用到时详查 → 详查后沉淀到本文件的对应章节）

### Hook 完整事件类型（29种，已核实 2026-04-29）

| 事件 | matcher | 可阻止 | 支持`if` | 触发时机 |
|------|--------|:------:|:------:|---------|
| SessionStart | `startup`/`resume`/`clear`/`compact` | ✗ | ✗ | 会话开始/恢复 |
| Setup | `init`/`maintenance` | ✗ | ✗ | `--init-only` 或 `-p --init/--maintenance` |
| SessionEnd | exit 原因 | ✗ | ✗ | 会话终止（observability） |
| InstructionsLoaded | 加载原因 | ✗ | ✗ | CLAUDE.md/rules 加载时 |
| UserPromptSubmit | — | ✓ | ✓ | 用户提交 prompt |
| UserPromptExpansion | 命令名 | ✓ | ✓ | 斜杠命令展开时 |
| PreToolUse | 工具名 | ✓ | ✓ | 工具执行前 |
| PostToolUse | 工具名 | ✓ | ✓ | 工具成功后 |
| PostToolUseFailure | 工具名 | ✓ | ✓ | 工具失败后（block 可截断错误不传给 Claude） |
| PostToolBatch | — | ✓ | ✗ | 一批并行工具调用之后 |
| PermissionRequest | 工具名 | ✓ | ✓ | 权限对话出现时 |
| PermissionDenied | 工具名 | ✗ | ✓ | auto 模式分类器拒绝时（可返回 `{retry:true}`） |
| Stop | — | ✓ | ✗ | Claude 响应完成时 |
| StopFailure | error 类型 | ✗ | ✗ | 因 API 错误终止 |
| PreCompact | `manual`/`auto` | ✓ | ✗ | 压缩前（block 可阻止压缩） |
| PostCompact | `manual`/`auto` | ✗ | ✗ | 压缩后 |
| CwdChanged | — | ✗ | ✗ | 工作目录变化（cd） |
| FileChanged | 字面文件名 `.envrc\|.env` | ✗ | ✗ | 监视文件变化 |
| Notification | 通知类型 | ✗ | ✗ | 通知发出时 |
| SubagentStart | agent 类型 | ✗ | ✗ | 子 Agent 启动 |
| SubagentStop | agent 类型 | ✗ | ✗ | 子 Agent 完成 |
| TeammateIdle | — | ✓ | ✗ | Agent 团队成员空闲 |
| TaskCreated | — | ✓ | ✗ | TaskCreate 创建任务时 |
| TaskCompleted | — | ✓ | ✗ | 任务标记完成时 |
| ConfigChange | source（policy 不可阻止） | ✓ | ✗ | 配置文件变更 |
| WorktreeCreate | — | ✓ | ✗ | worktree 创建中 |
| WorktreeRemove | — | ✗ | ✗ | worktree 删除中 |
| Elicitation | MCP server 名 | ✓ | ✗ | MCP 请求用户输入 |
| ElicitationResult | MCP server 名 | ✓ | ✗ | 用户响应 MCP 请求后 |

#### Matcher 语法
- `"*"` / `""` / 省略 → 匹配全部
- 仅字母数字下划线 + `|` → 精确串或竖线列表，如 `Bash` 或 `Edit|Write`
- 含其他字符 → JS 正则，如 `^Notebook`、`mcp__memory__.*`

#### `if` 条件字段（v2.1.85+）

仅在工具相关事件（PreToolUse/PostToolUse/PostToolUseFailure/PermissionRequest/PermissionDenied/UserPromptSubmit/UserPromptExpansion）支持。
**只能放一个权限规则，不支持 `&&` / `||` / 列表。**

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "if": "Bash(rm -rf *)",
        "command": ".claude/hooks/block-destructive.sh"
      }]
    }],
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "if": "Edit(*.ts)",
        "command": "./scripts/lint-typescript.sh"
      }]
    }]
  }
}
```

Bash 规则匹配每个子命令（先剥离前导 `VAR=value`）；文件工具规则按 glob 匹配 file_path。

#### 常用决策返回

```json
// PermissionDenied 让模型重试
{"hookSpecificOutput": {"hookEventName": "PermissionDenied", "retry": true}}

// PostToolUseFailure 截断错误并附加上下文
{"decision": "block", "reason": "...", "hookSpecificOutput": {"hookEventName": "PostToolUseFailure", "additionalContext": "..."}}

// PreCompact 阻止压缩
{"decision": "block", "reason": "Wait for pending tasks"}
```

#### Hook 通用字段
| 字段 | 必填 | 说明 |
|------|:----:|------|
| `type` | ✓ | `command` / `http` / `mcp_tool` / `prompt` / `agent` |
| `if` | ✗ | 权限规则（仅工具事件） |
| `timeout` | ✗ | 秒，默认 600（command）/ 30（prompt）/ 60（agent） |
| `statusMessage` | ✗ | hook 运行时的 spinner 文案 |
| `once` | ✗ | 仅 skills/agents 类型；session 内只跑一次 |

### 权限模式（6种）
| 模式 | 行为 |
|------|------|
| default | 标准提示 |
| acceptEdits | 自动接受文件编辑 |
| plan | 只读分析，不执行 |
| auto | AI分类器自动审批（研究预览） |
| dontAsk | 自动拒绝除白名单外 |
| bypassPermissions | 跳过提示（危险） |

### 计划任务调度方式
| 方式 | 运行位置 | 适用场景 |
|------|---------|---------|
| /loop | 当前会话 | 会话内轮询 |
| CronCreate | 当前会话 | 会话内一次性/周期 |
| Cloud tasks | Anthropic云 | 电脑关机也能跑 |
| GitHub Actions | CI管道 | Cron驱动的仓库任务 |

### Computer Use / Cowork
- Chrome集成：--chrome 启用浏览器自动化
- 桌面自动化：鼠标/键盘/截图控制（仅Apple Silicon Mac）
- GIF录制：记录多步浏览器交互

### 插件系统
- Plugin marketplace：官方和自定义市场
- 组件：skills + agents + hooks + MCP servers + LSP servers 打包
- LSP支持：Go to definition / Find references / Type info / Symbol listing

### Git 集成
- PR自动关联：gh pr create 自动链接会话
- Worktree隔离：claude --worktree name
- PR状态指示：Footer彩色标记审核状态
- GitHub Actions / GitLab CI/CD 集成

### CLI 高级参数
| 参数 | 用途 |
|------|------|
| --from-pr N | 恢复关联到PR的会话 |
| --fork-session | 从检查点分支新会话 |
| --bare | 最小模式（跳过hooks/skills/plugins/MCP） |
| --json-schema | 结构化输出验证 |
| --fallback-model | 主模型过载时降级 |
| --remote | 创建云端会话 |
| --remote-control | 启用远程控制 |
| --teleport | 从web会话切到终端 |
| --channels | 订阅MCP推送通道（实验） |

### 企业与部署
- 认证：Claude订阅 / Console API / SSO
- 云提供商：Amazon Bedrock / Google Vertex / Azure Foundry / LiteLLM
- 托管设置：组织级指令、权限、MCP白名单
- 沙箱：文件系统隔离 + 网络隔离 + 进程沙箱

## 常见反模式

| 反模式 | 修复 |
|--------|------|
| 厨房水槽会话（多主题混聊） | /exit开新会话 |
| CLAUDE.md过长（>200行） | 拆分到rules/skills |
| 全量加载规范 | rules条件加载 + skills按需加载 |
| MCP工具太多吃context | /mcp检查成本，禁用不用的 |
| 在对话中说规则（压缩后丢失） | 写入CLAUDE.md |

## 环境变量（已对齐 v2.1.123）

### 通用控制
| 变量 | 说明 |
|------|------|
| `CLAUDE_CODE_EFFORT_LEVEL` | 努力级别 low/medium/high/xhigh/max |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 自动压缩阈值(%) |
| `ANTHROPIC_MODEL` | 主模型覆盖 |
| `CLAUDE_CODE_SUBAGENT_MODEL` | 子 agent 模型覆盖 |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY` | 禁用自动记忆 |
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | 启用 Agent Teams |
| `BASH_DEFAULT_TIMEOUT_MS` | Bash 默认超时(ms) |
| `DEBUG` | 调试类别(api,hooks) |

### 渲染与体验（v2.1.89+）
| 变量 | 说明 |
|------|------|
| `CLAUDE_CODE_NO_FLICKER` | 设 1 启用 alt-screen 渲染 + 虚拟滚动 |

### 缓存控制（v2.1.108+）
| 变量 | 说明 |
|------|------|
| `ENABLE_PROMPT_CACHING_1H` | 设 1 开启 1 小时 prompt cache TTL（默认 5 分钟） |

### 子 Agent / 工作流（v2.1.117+）
| 变量 | 说明 |
|------|------|
| `CLAUDE_CODE_FORK_SUBAGENT` | 外部构建启用 forked subagent |

### 集成相关
| 变量 | 说明 |
|------|------|
| `CLAUDE_CODE_PERFORCE_MODE` | Perforce 工作流（添加 `p4 edit` 提示，v2.1.98+） |
| `CLAUDE_CODE_PLUGIN_KEEP_MARKETPLACE_ON_FAILURE` | 离线环境保留 marketplace 缓存（v2.1.90+） |
| `CLAUDE_CODE_USE_MANTLE` | 通过 Mantle 走 Bedrock（v2.1.94+） |
| `ANTHROPIC_BEDROCK_SERVICE_TIER` | Bedrock service tier 选择（v2.1.122+） |
| `ANTHROPIC_DEFAULT_*_MODEL_SUPPORTS` | 覆盖 effort/thinking 能力检测（v2.1.84+） |

## 详细参考

完整的配置结构、权限语法、Hook事件详情、MCP认证、Agent frontmatter等详见：
- [reference.md](reference.md) — 完整参考手册
