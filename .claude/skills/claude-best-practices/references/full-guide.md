# Claude Code 最佳实践指南

> 基于官方文档 https://code.claude.com/docs/zh-CN/best-practices 和实际使用经验总结。
> 最后更新：2026-03-18

---

## 一、核心原则

**Claude 的 context window 是最重要的资源。** 加载的内容越精简、越相关，Claude 表现越好。

所有配置设计的核心目标：
- **常驻 context**：只放 Claude 每次都必须知道的（CLAUDE.md）
- **条件加载**：编辑特定文件时才触发的规范（rules + paths）
- **按需加载**：手动触发或 Claude 判断相关时加载（skills）
- **隔离执行**：独立 context 中运行，不污染主对话（agents）

---

## 二、配置体系全景

### 目录结构

```
项目根目录/
├── CLAUDE.md                           # 项目级指令（每次会话加载）
├── .claude/
│   ├── CLAUDE.md                       # 等同于根目录 CLAUDE.md（二选一）
│   ├── settings.json                   # 项目设置（团队共享，提交 git）
│   ├── settings.local.json             # 本地设置（个人覆盖，gitignored）
│   ├── rules/                          # 条件规则（按文件路径自动触发）
│   │   ├── coding-standards.md         #   paths: **/*.java
│   │   ├── database-design.md          #   paths: **/mybatis/**, **/entity/**
│   │   └── mq-conventions.md           #   paths: **/mq/**, **/consumer/**
│   ├── skills/                         # 按需工作流（手动或自动触发）
│   │   ├── commit/SKILL.md             #   git 提交规范
│   │   ├── new-requirement/SKILL.md    #   新需求开发流程
│   │   ├── code-review/SKILL.md        #   代码审查清单
│   │   ├── query-redis/SKILL.md        #   Redis 查询工具
│   │   └── query-mysql/SKILL.md        #   MySQL 查询工具
│   ├── agents/                         # 子代理（独立 context 执行）
│   │   ├── code-reviewer.md            #   代码审查 agent
│   │   └── api-tester.md               #   接口测试 agent
│   └── memory/                         # 自动记忆（跨会话持久化）
│       ├── MEMORY.md                   #   索引文件（前200行自动加载）
│       └── *.md                        #   具体记忆文件

用户主目录/
├── ~/.claude/
│   ├── CLAUDE.md                       # 用户级指令（所有项目生效）
│   ├── settings.json                   # 用户级设置
│   ├── rules/                          # 用户级规则
│   ├── skills/                         # 用户级 skills
│   └── agents/                         # 用户级 agents
```

### 七大配置类型对比

| 类型 | 加载时机 | 合并方式 | 适合放什么 |
|------|---------|---------|----------|
| **CLAUDE.md** | 每次会话启动 | 累积（全部加载） | 构建命令、核心规范、架构边界 |
| **Rules** | 启动时或匹配文件时 | 累积（全部加载） | 按文件类型的编码规范 |
| **Skills** | 按需（Claude 判断或手动 `/skill`） | 同名覆盖 | 可重复工作流、工具操作 |
| **Agents** | 委托调用时 | 同名覆盖 | 隔离的专项任务（审查、测试） |
| **Memory** | 每次会话启动（前200行） | 按项目隔离 | 跨会话积累的经验和偏好 |
| **Settings** | 每次会话启动 | 字段覆盖 | 权限、hooks、MCP、环境变量 |
| **Hooks** | 特定事件触发 | 合并（全部执行） | 确定性操作（编译检查、格式化） |

---

## 三、优先级规则（重要）

### 不同配置类型，优先级方向不同

| 配置类型 | 优先级（高 → 低） | 说明 |
|---------|----------------|------|
| **CLAUDE.md** | 全部累积加载 | 不存在覆盖，冲突时更具体的优先 |
| **Rules** | 全部累积加载 | 同上，项目级比用户级更具体 |
| **Skills** | Managed > **User > Project** | ⚠️ 用户级覆盖项目级 |
| **Agents** | CLI > **Project > User** > Plugin | 项目级覆盖用户级 |
| **Settings** | Managed > CLI > **Local > Project > User** | Local（settings.local.json）最常用的覆盖层 |
| **Hooks** | 全部合并执行 | 不存在覆盖，所有层级的 hooks 都会执行 |

### 关键注意点

1. **Skills 和 Agents 的优先级方向是反的**
   - Skills：用户级 > 项目级（个人 skill 覆盖团队 skill）
   - Agents：项目级 > 用户级（团队 agent 覆盖个人 agent）

2. **CLAUDE.md 和 Rules 是累积的，不会覆盖**
   - 用户级和项目级的内容都会加载
   - 如果两条规则冲突，Claude 可能随机选一条
   - 要避免冲突，不要在不同层级写矛盾的规则

3. **Settings 的数组字段（permissions、hooks）是合并的**
   - 用户级 allow + 项目级 allow = 最终的 allow 列表
   - 但 deny 优先于 allow

---

## 四、Rules vs Skills vs Agents 选型指南

这三者容易混淆，核心区别：

| | Rules | Skills | Agents |
|---|---|---|---|
| **触发方式** | 自动（文件匹配） | 按需（Claude 判断/手动调用） | 委托（显式请求） |
| **占用 context** | 主对话 | 主对话 | 独立 context |
| **能否限定文件范围** | ✅ paths 字段 | ❌ | ❌ |
| **适合** | 编码规范、风格约束 | 工作流、工具操作 | 隔离的分析任务 |

### 判断流程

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

---

## 五、CLAUDE.md 编写原则

### 该放什么

| ✅ 放 | ❌ 不放 |
|------|--------|
| Claude 无法从代码推断的构建命令 | Claude 读代码就能弄清的东西 |
| 与默认不同的核心架构规则 | 标准语言约定 |
| 系统边界和模块职责 | 详细 API 文档（改为链接） |
| 开发工作流程 | 经常变化的信息（用 memory） |
| 常见陷阱 | 长篇教程或解释 |

### 大小控制

- 目标 **< 200 行**，越短遵守度越高
- 超过 200 行时拆分到 rules 或用 `@path` 导入
- 判断标准：*"删除这条，Claude 会犯错吗？不会就删。"*

### `@` 导入语法

```markdown
# 在 CLAUDE.md 中引用其他文件
- 框架规范：@/path/to/xxx/CLAUDE.md
- 个人偏好：@~/.claude/my-preferences.md
```

导入的文件在启动时展开加载，支持递归（最深 5 层）。

---

## 六、Rules 使用指南

### 基本格式

```markdown
---
paths:
  - "**/*.java"           # 所有 Java 文件
  - "src/api/**/*.ts"     # 特定目录
  - "**/*.{ts,tsx}"       # 多扩展名
---

# 规则标题
- 具体规则内容
```

### 有 paths vs 无 paths

| | 有 paths | 无 paths |
|---|---|---|
| 加载时机 | Claude 处理匹配文件时 | 每次会话启动 |
| context 消耗 | 按需，省 token | 每次都消耗 |
| 适合 | 文件类型特定的规范 | 通用规则 |

### 符号链接共享

多项目共享同一套 rules：
```bash
ln -s ~/shared-claude-rules .claude/rules/shared
```

---

## 七、会话管理最佳实践

### /exit vs /clear

| 操作 | session ID | 名称 | 对话历史 | 适用场景 |
|------|-----------|------|---------|---------|
| `/exit` + `claude` | **新建** | **新建** | 空 | 切换到不同主题 ✅ |
| `/clear` | 不变 | 不变 | **清空** | 同主题内 context 太脏 |
| `claude --continue` | 复用上次 | 不变 | 保留 | 继续上次工作 |
| `claude --resume` | 选择历史 | 不变 | 保留 | 回到特定会话 |

**原则：一个 session 一个主题。** 切换主题用 `/exit`，不用 `/clear`。

### 会话命名

每次会话主题明确后（前 2-3 轮对话），用 `/rename <简短中文描述>` 命名。
这样 `/resume` 时能快速找到历史会话。

### Context 管理技巧

| 技巧 | 说明 |
|------|------|
| `/btw` | 侧边提问，答案不进入对话历史，不消耗 context |
| `/compact` | 手动压缩对话，可指定保留重点 `/compact 保留API变更` |
| `Esc` | 中途停止 Claude，context 保留，可重定向 |
| `Esc + Esc` | 打开 rewind 菜单，回退到历史检查点 |
| Subagents | 委托探索任务，在独立 context 中执行，不污染主对话 |
| Plan Mode (`Shift+Tab`) | 只读分析模式，Claude 不做修改 |

---

## 八、Hooks 使用指南

Hooks 是确定性操作保障，与 CLAUDE.md 指令不同，hooks **保证执行**。

### 可用事件

| 事件 | 触发时机 |
|------|---------|
| `SessionStart` | 会话开始 |
| `PreToolUse` | 工具执行前 |
| `PostToolUse` | 工具执行后 |
| `Stop` | Claude 完成响应 |
| `PreCompact` | context 压缩前 |
| `SessionEnd` | 会话结束 |

### 配置示例

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "编辑 Java 文件后自动编译检查的脚本"
          }
        ]
      }
    ]
  }
}
```

### 适合用 Hook 的场景

- 编辑后自动编译/lint 检查
- 阻止写入敏感文件或目录
- 提交前自动运行测试
- 每次文件变更后格式化

---

## 九、其他实用特性

### 非交互模式（CI/自动化）

```bash
# 一次性查询
claude -p "分析这个项目的结构"

# JSON 输出（脚本解析）
claude -p "列出所有 API 端点" --output-format json

# 批量处理
for file in $(cat files.txt); do
  claude -p "迁移 $file" --allowedTools "Edit,Bash(git commit *)"
done
```

### 并行会话模式

- **Writer/Reviewer 模式**：一个 Claude 写代码，另一个 Claude 审查
- **Test-first 模式**：一个 Claude 写测试，另一个 Claude 写实现
- **扇出模式**：批量文件迁移，每个文件一个 Claude 实例

### MCP Servers

通过 `claude mcp add` 连接外部工具（Notion、Figma、数据库等），扩展 Claude 的能力边界。

### Plugins

`/plugin` 浏览安装社区打包的 skills+hooks+agents+MCP 组合。

---

## 十、常见反模式与修复

| 反模式 | 问题 | 修复 |
|--------|------|------|
| **厨房水槽会话** | 一个会话里聊多个不相关主题 | /exit 开新会话，一个 session 一个主题 |
| **反复改正** | 改正 2 次以上，context 被失败方法污染 | /exit 重开，用更好的初始提示 |
| **CLAUDE.md 过长** | 超过 200 行，规则被忽略 | 拆分到 rules/skills，无情修剪 |
| **无限探索** | 让 Claude "调查"却不限范围，读上百个文件 | 用 subagent 探索，或明确限定范围 |
| **信任不验证** | 看起来合理就用，不跑测试 | 提供验证手段：测试、脚本、截图 |
| **全量加载规范** | 所有规范放 CLAUDE.md 每次加载 | 拆分到 rules（paths 条件加载）和 skills（按需加载） |
| **用 /clear 切主题** | session 名称和历史被覆盖 | 用 /exit 开新 session |

---

