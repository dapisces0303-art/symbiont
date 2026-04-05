# Claude Code 完整参考手册

## Settings.json 完整结构

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",

  // === 权限 ===
  "permissions": {
    "allow": ["Bash(git *)", "Read(/src/**)", "WebFetch(domain:github.com)"],
    "deny": ["Bash(rm -rf)", "Read(.env)"]
  },

  // === 环境变量 ===
  "env": {
    "NODE_ENV": "development",
    "HTTP_PROXY": "http://127.0.0.1:7890",
    "HTTPS_PROXY": "http://127.0.0.1:7890"
  },

  // === Hooks ===
  "hooks": {
    "PreToolUse": [{ "matcher": "Bash", "hooks": [{ "type": "command", "command": "..." }] }],
    "PostToolUse": [{ "matcher": "Edit", "hooks": [{ "type": "command", "command": "..." }] }]
  },

  // === MCP ===
  "enableAllProjectMcpServers": true,
  "enabledMcpjsonServers": ["github"],
  "disabledMcpjsonServers": ["filesystem"],

  // === 模型 ===
  "model": "opus",
  "effortLevel": "medium",  // low|medium|high（跨会话持久化）

  // === Memory ===
  "autoMemoryDirectory": "~/.claude/memory",  // 仅user/local/managed scope有效
  "cleanupPeriodDays": 30,

  // === 其他 ===
  "respectGitignore": true,
  "agent": "code-reviewer",  // 主线程用指定agent
  "includeGitInstructions": true,  // 是否包含内置git指令
  "outputStyle": "Explanatory"  // 输出风格
}
```

**注：** `theme`/`language` 存储在 `~/.claude.json`（UI偏好），不在 `settings.json`。`sandbox` 通过 `/sandbox` 命令控制。

## 权限语法完整参考

### Bash命令匹配
```
Bash                      # 所有bash命令
Bash(*)                   # 等同于Bash
Bash(npm run build)       # 精确匹配
Bash(npm run *)           # npm run开头（有空格边界）
Bash(npm*)                # npm开头（无空格边界，含npmx等）
Bash(git * main)          # git ... main模式
Bash(* --version)         # 以--version结尾
```

### 文件路径匹配
```
Read(./.env)              # 相对当前工作目录
Read(src/**)              # 相对cwd，递归
Read(/src/**)             # 相对项目根目录，递归
Read(~/.ssh/config)       # 相对home目录
Read(//Users/me/file)     # 绝对路径（双斜杠开头）
Edit(src/**/*.ts)         # glob模式
```

### 其他工具匹配
```
WebFetch(domain:github.com)
WebFetch(domain:*.example.com)
mcp__servername            # MCP服务器所有工具
mcp__servername__toolname  # MCP特定工具
Agent(Explore)             # 特定subagent
```

### 优先级规则
1. Hook阻止（exit 2）→ 完全阻止
2. Deny规则 → 阻止
3. Ask → 提示用户
4. Allow规则 → 通过

## Hooks 事件完整参考

### 所有事件类型

| 事件 | 触发时机 | 可阻止 | Matcher匹配 |
|------|---------|--------|------------|
| SessionStart | 会话开始/恢复/压缩后 | ✓ | startup/resume/compact/clear |
| SessionEnd | 会话结束 | ✗ | clear/resume/logout/prompt_input_exit等 |
| InstructionsLoaded | CLAUDE.md/rules加载 | ✗ | session_start/nested_traversal/path_glob_match等 |
| UserPromptSubmit | 用户提交前（exit 2可阻止） | ✓ | - |
| PreToolUse | 工具执行前 | ✓ | 工具名（正则） |
| PermissionRequest | 权限对话 | ✓ | 工具名（正则） |
| PostToolUse | 工具成功后（exit 2仅显示stderr给Claude，不阻止） | ✗ | 工具名（正则） |
| PostToolUseFailure | 工具失败后 | ✗ | 工具名（正则） |
| Stop | Claude停止 | ✓ | - |
| StopFailure | API错误停止（exit code忽略） | ✗ | rate_limit/server_error等 |
| Notification | 通知发出 | ✗ | permission_prompt/idle_prompt等 |
| SubagentStart | 子Agent启动（exit 2仅显示stderr，不阻止） | ✗ | Agent类型 |
| SubagentStop | 子Agent完成 | ✓ | Agent类型 |
| TeammateIdle | Team成员空闲 | ✓ | - |
| TaskCreated | 任务创建（TaskCreate工具） | ✓ | - |
| TaskCompleted | 任务标记完成 | ✓ | - |
| ConfigChange | 配置变化（policy_settings不可阻止） | ✓ | user_settings/project_settings/local_settings/skills等 |
| CwdChanged | 工作目录变化 | ✗ | - |
| FileChanged | 监视文件变化 | ✗ | 文件名basename |
| PreCompact | 压缩前 | ✗ | manual/auto |
| PostCompact | 压缩后 | ✗ | manual/auto |
| WorktreeCreate | 工作树创建 | ✓ | - |
| WorktreeRemove | 工作树删除 | ✗ | - |
| Elicitation | MCP服务器请求用户输入 | ✓ | MCP服务器名 |
| ElicitationResult | 用户响应MCP请求后 | ✓ | MCP服务器名 |

**共27个事件。** PostToolUse不可阻止（工具已执行，exit 2仅将stderr反馈给Claude）。

### Hook脚本stdin JSON结构

#### 通用字段（所有事件）
```json
{
  "session_id": "abc123",
  "transcript_path": "/path/to/transcript.jsonl",
  "cwd": "/working/directory",
  "permission_mode": "default",
  "hook_event_name": "PreToolUse"
}
```

#### PreToolUse额外字段
```json
{ "tool_name": "Bash", "tool_input": { "command": "rm -rf .git" } }
```

#### PostToolUse额外字段
```json
{
  "tool_name": "Write",
  "tool_input": { "file_path": "/path", "content": "..." },
  "tool_response": { "filePath": "/path", "success": true },
  "tool_use_id": "toolu_01ABC..."
}
```

#### UserPromptSubmit额外字段
```json
{ "prompt": "用户输入的内容" }
```

#### SessionStart额外字段
```json
{ "source": "startup|resume|clear|compact" }
```

### Hook输出JSON结构

#### PreToolUse输出（可修改输入、控制权限）
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "allow|deny|ask",
    "permissionDecisionReason": "说明",
    "updatedInput": { "command": "修改后的命令" }
  }
}
```

#### PermissionRequest输出
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PermissionRequest",
    "decision": { "behavior": "allow|deny|ask" }
  }
}
```

#### SessionStart/UserPromptSubmit输出
```json
{ "additionalContext": "注入到Claude context的文本" }
```

#### Stop输出
```json
{ "continue": false, "stopReason": "停止原因" }
```

### 实用Hook示例

#### 阻止危险命令
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "INPUT=$(cat); CMD=$(echo $INPUT | jq -r '.tool_input.command // empty'); if echo $CMD | grep -qE 'rm -rf|dd |chmod 777'; then echo 'Blocked dangerous command' >&2; exit 2; fi; exit 0"
      }]
    }]
  }
}
```

#### 桌面通知（macOS）
```json
{
  "hooks": {
    "Notification": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "osascript -e 'display notification \"Claude Code needs attention\" with title \"Claude Code\"'"
      }]
    }]
  }
}
```

#### 压缩后重注入上下文
```json
{
  "hooks": {
    "SessionStart": [{
      "matcher": "compact",
      "hooks": [{
        "type": "command",
        "command": "echo 'Remember: Use Maven 3.8.5, Java 21. Sprint: auth refactor.'"
      }]
    }]
  }
}
```

## MCP 完整配置

### 三种传输协议
```json
{
  "mcpServers": {
    "local-tool": {
      "type": "stdio",
      "command": "/path/to/server",
      "args": ["--arg1", "val"],
      "env": { "KEY": "value" }
    },
    "remote-api": {
      "type": "http",
      "url": "https://api.example.com/mcp",
      "headers": { "Authorization": "Bearer ${TOKEN}" }
    },
    "event-stream": {
      "type": "sse",
      "url": "https://events.example.com/mcp"
    }
  }
}
```

### OAuth认证配置
```json
{
  "mcpServers": {
    "oauth-server": {
      "type": "http",
      "url": "https://api.example.com/mcp",
      "oauth": {
        "callbackPort": 8080,
        "authServerMetadataUrl": "https://auth.example.com/.well-known/openid-configuration",
        "clientId": "${OAUTH_CLIENT_ID}",
        "clientSecret": "${OAUTH_CLIENT_SECRET}"
      }
    }
  }
}
```

### 配置位置优先级
1. Managed: `/Library/Application Support/ClaudeCode/managed-mcp.json`
2. User: `~/.claude.json`（mcpServers字段）
3. Project: `.mcp.json`
4. Local: `~/.claude.json`（per-project）

## Agent/Subagent 完整参考

### Agent定义Frontmatter所有字段

```markdown
---
name: my-agent              # 必需，唯一标识（lowercase, hyphens）
description: When to use     # 必需，触发描述
tools: Read, Grep, Glob      # 工具白名单CSV
disallowedTools: Write        # 工具黑名单CSV
model: sonnet                 # sonnet|opus|haiku|inherit|完整模型名
permissionMode: acceptEdits   # default|acceptEdits|plan|dontAsk|bypassPermissions
maxTurns: 10                  # 最大agentic轮次
skills:                       # 启动时注入完整skill内容（不继承父级，需显式列出）
  - api-conventions
mcpServers:                   # MCP服务器
  - github
hooks:                        # Agent级hooks
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./validate.sh"
memory: project               # agent独立memory目录：user=~/.claude/agent-memory/<name>/，project=.claude/agent-memory/<name>/，local=.claude/agent-memory-local/<name>/
background: false             # 后台运行
effort: high                  # low|medium|high|max
isolation: worktree           # git工作树隔离
---

Agent的系统提示内容...
```

### Agent与父级的继承关系（重要）

| 内容 | 是否继承/共享 | 说明 |
|------|-------------|------|
| CLAUDE.md | **是** | 正常加载 |
| tools | **是（可覆盖）** | 不指定则继承父级所有工具含MCP |
| skills | **否** | 不继承父级skills，必须在frontmatter显式列出 |
| memory | **否** | 有独立的`agent-memory/`目录，与主会话`memory/`完全分开 |

### 工具限制语法
```markdown
# 白名单
tools: Read, Grep, Glob, Bash

# 限制subagent
tools: Agent(worker, researcher), Read, Bash

# 黑名单
disallowedTools: Write, Edit, Agent
```

### Worktree隔离
- 创建：`.claude/worktrees/<name>/`，分支`worktree-<name>`
- 无改动自动清理，有改动提示保留
- 需在.gitignore中添加`.claude/worktrees/`

## CLI 完整参数参考

### 会话控制
```bash
claude                        # 交互式新会话
claude "query"                # 带初始prompt
claude -p "query"             # 打印模式（非交互）
claude -c                     # 继续最近会话
claude -r "name"              # 按名恢复
claude -r                     # 交互式选择
claude -r id --fork-session   # Fork会话
claude -n "name"              # 命名新会话
claude -w feature             # Worktree隔离
```

### 模型与行为
```bash
--model opus                  # 模型选择
--agent code-reviewer         # 使用指定agent
--permission-mode plan        # 权限模式
--effort high                 # 努力级别（low/medium/high/max）
--max-turns 5                 # 最大轮次
--max-budget-usd 5.00         # 花费限制
--fallback-model sonnet       # 备用模型
```

### 提示与上下文
```bash
--system-prompt "..."         # 自定义系统提示
--system-prompt-file ./f      # 从文件加载
--append-system-prompt "..."  # 追加提示
--tools "Bash,Read"           # 限制工具
--disallowedTools "Write"     # 禁用工具
--allowedTools "Bash(git*)"   # 预批准工具
--add-dir ../other-project    # 添加目录
--mcp-config ./mcp.json       # MCP配置
```

### 输出格式
```bash
--output-format text          # 纯文本（默认）
--output-format json          # JSON
--output-format stream-json   # 流式JSON
--json-schema '{"type":...}'  # JSON Schema验证
```

### 特殊模式
```bash
--bare                        # 最小模式（跳过发现）
--debug "api,hooks"           # 调试日志
--verbose                     # 完整输出
--dangerously-skip-permissions # 跳过权限（危险）
--chrome                      # 启用Chrome集成
```

### 退出码
| 码 | 含义 |
|----|------|
| 0 | 成功 |
| 1 | 认证失败 |
| 2 | Hook阻止 |
| 124 | 超时 |

## 斜杠命令完整列表

### 会话管理
| 命令 | 功能 |
|------|------|
| /resume [session] | 恢复会话 |
| /continue | 恢复最近会话 |
| /rename [name] | 重命名会话 |
| /branch, /fork | 创建会话分支 |
| /clear, /reset, /new | 清除历史 |

### 配置与设置
| 命令 | 功能 |
|------|------|
| /config, /settings | 设置界面 |
| /memory | 编辑记忆 |
| /keybindings | 快捷键配置 |
| /permissions | 权限管理 |
| /hooks | 查看hooks |
| /agents | 管理subagent |
| /mcp | MCP管理 |

### 查询与分析
| 命令 | 功能 |
|------|------|
| /context | context使用可视化 |
| /cost | token统计 |
| /diff | 交互式diff |
| /export [file] | 导出会话 |

### 模型与模式
| 命令 | 功能 |
|------|------|
| /model [name] | 切换模型 |
| /effort [level] | 努力级别 |
| /fast [on\|off] | 快速模式 |
| /plan | 计划模式 |
| /compact [focus] | 压缩context |

### 其他
| 命令 | 功能 |
|------|------|
| /init | 初始化CLAUDE.md |
| /doctor | 诊断问题 |
| /security-review | 安全审查 |
| /rewind, /checkpoint | 回退到之前状态 |
| /help | 帮助 |
| /exit, /quit | 退出 |

## 快捷键完整参考

### 默认绑定
| 快捷键 | 功能 |
|--------|------|
| Enter | 提交消息 |
| Escape | 取消/Vim模式切换 |
| Esc+Esc | 回退到历史节点 |
| Shift+Tab | 循环权限模式（default/acceptEdits/plan/auto等） |
| Option+P (macOS) / Alt+P | 切换模型 |
| Option+T (macOS) / Alt+T | 切换扩展思考（需/terminal-setup） |
| Option+O (macOS) / Alt+O | 切换Fast模式 |
| Ctrl+G 或 Ctrl+X Ctrl+E | 在外部编辑器打开 |
| Ctrl+B | 后台化当前任务（tmux用户按两次） |
| Ctrl+T | 切换任务列表显示 |
| Ctrl+L | 清空终端屏幕（保留对话历史） |
| Ctrl+K | 删除到行尾 |
| Ctrl+U | 从光标到行首删除 |
| Ctrl+Y | 粘贴已删除文本 |
| Ctrl+O | 切换详细输出模式 |
| Ctrl+R | 历史搜索 |
| Ctrl+V / Cmd+V | 粘贴图片 |
| Ctrl+C | 中断（不可重绑） |
| Ctrl+D | 退出（不可重绑） |

### keybindings.json格式
```json
{
  "$schema": "https://www.schemastore.org/claude-code-keybindings.json",
  "bindings": [{
    "context": "Chat",
    "bindings": {
      "ctrl+k ctrl+s": "chat:submit",
      "ctrl+u": null
    }
  }]
}
```

### 上下文（Contexts）
Chat, Global, Autocomplete, Confirmation, Settings, Transcript, HistorySearch, Task, DiffDialog, ModelPicker

### Chord绑定
```json
"ctrl+k ctrl+s": "chat:submit"  // 先按Ctrl+K，释放，再按Ctrl+S
```

## IDE 集成参考

### VS Code
| 快捷键 | 功能 |
|--------|------|
| Cmd/Ctrl+Esc | 切换焦点 |
| Option/Alt+K | @-mention引用 |
| Cmd/Ctrl+Shift+Esc | 新标签打开 |
| Cmd/Ctrl+N | 新对话（需Claude焦点） |
| Shift+Enter | 多行输入 |
| Option/Alt+T | 切换thinking |
| Ctrl+O | 详细模式 |
| Ctrl+G | 编辑器打开计划 |

#### @-mention语法
```
@file.ts           # 整个文件
@file.ts#5-10      # 行范围
@src/components/   # 目录（尾部斜杠）
@browser           # Chrome集成
@terminal:name     # 终端输出
```

### JetBrains（IntelliJ/PyCharm/WebStorm等）
| 快捷键 | 功能 |
|--------|------|
| Cmd/Ctrl+Esc | 打开Claude |
| Cmd+Option+K / Alt+Ctrl+K | 文件引用 |

**配置注意**：Settings→Terminal中取消"Move focus to editor with Escape"

## 环境变量参考

| 变量 | 说明 |
|------|------|
| ANTHROPIC_API_KEY | API密钥（设置后优先于订阅） |
| ANTHROPIC_MODEL | 指定模型名 |
| ANTHROPIC_BASE_URL | 代理/网关覆盖API端点 |
| CLAUDE_CODE_EFFORT_LEVEL | 努力级别：low/medium/high/max/auto |
| CLAUDE_AUTOCOMPACT_PCT_OVERRIDE | 自动压缩阈值(1-100)，默认95% |
| CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING | 设为1禁用自适应思考（Opus/Sonnet 4.6） |
| MAX_THINKING_TOKENS | 思考token预算（需DISABLE_ADAPTIVE_THINKING=1时生效） |
| CLAUDE_CODE_DISABLE_BACKGROUND_TASKS | 设为1禁用后台任务 |
| CLAUDE_CODE_SIMPLE | 设为1启用最小化模式（--bare同效） |
| CLAUDE_CODE_SUBAGENT_MODEL | 覆盖subagent使用的模型 |
| CLAUDE_ENV_FILE | Shell脚本路径，每次Bash命令前source（用于virtualenv持久化） |
| CLAUDE_CODE_DISABLE_AUTO_MEMORY | 设为1禁用自动记忆 |
| CLAUDE_CODE_DISABLE_BACKGROUND_TASKS | 设为1禁用后台任务（含Ctrl+B） |
| BASH_DEFAULT_TIMEOUT_MS | Bash命令默认超时 |
| BASH_MAX_TIMEOUT_MS | Bash命令最大超时 |
| HTTP_PROXY / HTTPS_PROXY | 代理设置 |

**注：** `CLAUDE_PROJECT_DIR` 未在官方环境变量文档中确认，慎用。

## Memory 系统参考

### 记忆文件格式
```markdown
---
name: memory-name
description: 一行描述（用于判断相关性）
type: user|feedback|project|reference
---

记忆内容...
```

### 什么该存/不该存
**该存**：用户画像、行为纠正、项目决策、外部资源指向
**不该存**：代码模式（看代码）、git历史（git log）、调试方案（在代码中）、CLAUDE.md已有的、临时任务状态

---

## Bootstrap 启动流程（内部架构参考）

Claude Code 启动时经历 7 个阶段（来源：社区对内部架构的分析）：

| 阶段 | 内容 |
|------|------|
| 1 | **预取副作用**：并行预热 MDM 原始读取、钥匙串、项目扫描 |
| 2 | **环境守卫**：警告处理 + 环境变量检查 |
| 3 | **CLI 解析 + Trust Gate**：解析参数，判断是否受信任（此处有信任门） |
| 4 | **并行加载**：`setup()` + commands/agents 同时加载（无编译依赖） |
| 5 | **延迟初始化**：Trust Gate 通过后激活 plugin_init / skill_init / mcp_prefetch / session_hooks |
| 6 | **模式路由**：local / remote / ssh / teleport / direct-connect / deep-link |
| 7 | **QueryEngine 主循环**：启动 prompt 提交循环 |

**关键意义**：
- Trust Gate 在 CLI 解析后、延迟初始化前 — 未受信任时 plugin/skill/MCP 不会加载
- `--bare` 模式跳过发现阶段（stages 4-5），适合最小化启动
- remote/ssh/teleport/direct-connect/deep-link 是并列的模式分支，不是嵌套关系

## 权限处理器架构（内部参考）

Claude Code 的工具权限系统有三种处理器模式（对应 hooks/toolPermission/ 子系统）：

| 处理器 | 适用场景 | 行为特征 |
|--------|---------|---------|
| coordinatorHandler | Coordinator / Orchestrator Agent | 作为调度者，可向下授权给 worker |
| interactiveHandler | 标准交互式会话 | 弹出权限对话，等待用户确认 |
| swarmWorker | Agent Teams 中的 Worker 角色 | 继承 coordinator 的授权，减少弹窗 |

**实践意义**：Agent Teams 中 worker 使用 swarmWorker 处理器，这解释了为什么 Teams 模式下 worker agent 权限行为与普通 subagent 不同。
