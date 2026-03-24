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
  "defaultMode": "default",  // default|acceptEdits|plan|dontAsk|bypassPermissions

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
  "alwaysThinkingEnabled": true,

  // === Memory ===
  "autoMemoryDirectory": "~/.claude/memory",
  "cleanupPeriodDays": 30,

  // === UI ===
  "language": "简体中文",
  "theme": "auto",

  // === 沙箱 ===
  "sandbox": {
    "enabled": false,
    "network": { "allowedDomains": ["github.com"] },
    "filesystem": { "allowRead": ["/tmp"], "allowWrite": ["./output"] }
  },

  // === 其他 ===
  "respectGitignore": true,
  "plansDirectory": "./.claude/plans",
  "agent": "code-reviewer"  // 主线程用指定agent
}
```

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
| SessionStart | 会话开始/恢复/压缩后 | ✓ | 来源：startup/resume/compact/clear |
| InstructionsLoaded | CLAUDE.md加载 | ✗ | - |
| UserPromptSubmit | 用户提交前 | ✓ | - |
| PreToolUse | 工具执行前 | ✓ | 工具名（正则） |
| PermissionRequest | 权限对话 | ✓ | 工具名（正则） |
| PostToolUse | 工具成功后 | ✓ | 工具名（正则） |
| PostToolUseFailure | 工具失败后 | ✓ | 工具名（正则） |
| Stop | Claude停止 | ✓ | - |
| StopFailure | API错误停止 | ✗ | - |
| Notification | 通知发出 | ✗ | 通知类型 |
| SubagentStart | 子Agent启动 | ✓ | Agent类型 |
| SubagentStop | 子Agent完成 | ✓ | Agent类型 |
| TeammateIdle | Team成员空闲 | ✓ | - |
| TaskCompleted | 任务完成 | ✓ | - |
| ConfigChange | 配置变化 | ✗ | 配置源 |
| PreCompact | 压缩前 | ✗ | - |
| PostCompact | 压缩后 | ✗ | - |
| WorktreeCreate | 工作树创建 | ✗ | - |
| WorktreeRemove | 工作树删除 | ✗ | - |
| SessionEnd | 会话结束 | ✗ | 结束原因（1.5s超时） |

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
{ "tool_name": "Edit", "tool_input": { "file_path": "/path/to/file.js" } }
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
skills:                       # 预加载技能列表
  - api-conventions
mcpServers:                   # MCP服务器
  - github
hooks:                        # Agent级hooks
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./validate.sh"
memory: project               # user|project|local
background: false             # 后台运行
effort: high                  # low|medium|high|max
isolation: worktree           # git工作树隔离
---

Agent的系统提示内容...
```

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
| Shift+Tab | 循环权限模式 |
| Cmd/Meta+P | 模型选择器 |
| Cmd/Meta+T | 切换扩展思考 |
| Ctrl+G | 外部编辑器 |
| Ctrl+S | 存储提示 |
| Ctrl+V | 粘贴图片 |
| Ctrl+\_ | 撤销 |
| Ctrl+O | 切换详细模式 |
| Ctrl+R | 历史搜索 |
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
| CLAUDE_CODE_EFFORT_LEVEL | 努力级别 |
| CLAUDE_AUTOCOMPACT_PCT_OVERRIDE | 压缩阈值(%) |
| MAX_THINKING_TOKENS | 思考token预算 |
| CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING | 禁用自适应思考 |
| CLAUDE_CODE_DISABLE_BACKGROUND_TASKS | 禁用后台任务 |
| CLAUDE_CODE_SIMPLE | 简单模式 |
| DEBUG | 调试类别(api,hooks) |
| ANTHROPIC_API_KEY | API密钥 |
| HTTP_PROXY / HTTPS_PROXY | 代理 |
| CLAUDE_PROJECT_DIR | Hook中的项目目录 |
| CLAUDE_ENV_FILE | SessionStart Hook中持久化环境变量 |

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
