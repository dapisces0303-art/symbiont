# Anthropic · 长程编码 agent 的 Effective Harnesses

> 原文：[anthropic.com/engineering/effective-harnesses-for-long-running-agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
> 作者：Justin Young（Code RL & Claude Code 团队）
> 一句话：跨多个 context window 的编码任务，**靠 compaction 不够**——必须显式 handoff + 双 agent 分工 + 强制初始化检查。

## 一、问题诊断：两大失败模式

即使有 context compaction，跨 context window 持续推进编码任务也很难。Opus 4.5 + Claude Agent SDK 跑长循环依然会掉链子。

| 失败模式 | 表现 |
|---|---|
| **One-shotting**（一口气干完） | 在单 session 内试图完成整个 app，context 耗尽，留下半完成功能 |
| **过早宣布完成** | 部分功能 work 后，agent 自认任务结束 |

灵感来源：**观察日常高效软件工程师怎么干活**——版本控制、清晰交接、增量推进、清晰 commit message。

## 二、解决方案：双 agent 分工

### Initializer Agent（首 session 特化）

负责"建场"：

1. **`init.sh`** —— 启动开发服务器的脚本
2. **`claude-progress.txt`** —— 工作日志 + checkpoint
3. **初始 git commit** —— 建立版本控制基础
4. **`feature_list.json`** —— 结构化的功能清单（初始状态全为"failed"）

#### feature 定义示例（原文示意）

```json
{
  "category": "functional",
  "description": "New chat button creates fresh conversation",
  "steps": [
    "Navigate to main interface",
    "Click 'New Chat' button",
    "..."
  ],
  "passes": false
}
```

### Coding Agent（后续 session 通用）

每个 session 的强制开场流程：

```
1. pwd                              ← 确认工作目录
2. read claude-progress.txt         ← 上次进度
3. read feature_list.json           ← 下一个目标
4. git log --oneline -N             ← 最近改动
5. ./init.sh                        ← 启动 app
6. 跑基础端到端测试                  ← 验证环境健康
7. 选最高优先级 passes=false 项
8. 单 feature 实现 + 端到端测试
9. git commit + 更新 progress
```

**关键约束：每个 session 只做一个 feature**。

## 三、关键设计选择

### 1. JSON 比 Markdown 更抗篡改

> 原话短引：模型对 JSON 文件的不当修改或覆盖可能性更小

具体规则：

- agent **只允许改 `passes` 字段**
- 用**强硬措辞的禁令**写在 prompt 里："移除或编辑测试是不可接受的"
- 防止 agent 通过"修改 spec 让自己看起来通过"来作弊

### 2. 显式 handoff > 隐式 compaction

不依赖 Claude Code 自动压缩：

- `claude-progress.txt` 是**人写的（agent 写的）显式状态交接机制**
- `git history` 提供**可审查工作轨迹**
- `feature_list.json` 是**共识基准（single source of truth）**

下个 agent 不靠"模型记忆"，靠**文件契约**。

### 3. 端到端浏览器测试（不只是单测）

发现：Claude 经常单测过但端到端没验证。

- 接入 **Puppeteer MCP** 用于浏览器自动化
- prompt 明确要求"以真实用户视角"测试
- 截图验证

仍有局限：

- vision + 浏览器自动化抓不到所有 bug 类型
- 例如浏览器原生 alert modal 抓不到

## 四、失败模式 → 对策对照表

| 问题 | Initializer 对策 | Coding agent 对策 |
|---|---|---|
| 过早宣布完成 | 建立 200+ 条 feature list | 每 session 只选 1 个；严格测试后才标 passes=true |
| 留下 bug / 没文档化的进展 | 初始 git repo + progress 文件 | session 开始读 progress / git log / 跑基础测试；结束 commit + 更新 progress |
| feature 虚假完成 | feature list 结构化定义 | 自我验证所有 feature，仅严格测试后标 "passing" |
| agent 不知道怎么跑 app | 写 `init.sh` 启动脚本 | session 开始读 `init.sh` |

## 五、典型 session 开场（原文意思 · 本仓改写）

```
[Assistant] 先弄清当前状态
[Bash] pwd                          → /workspace/clone-of-claude-ai
[Read] claude-progress.txt          → Session 23: 完成侧边栏 / 主题切换
                                      下一步: 搜索功能
[Bash] git log --oneline -5         → 最近 5 个 commit
[Bash] ./init.sh                    → server on :3000
[Browser] 基础测试: 新建对话 / 发消息 / 收到回复 ✓
[Assistant] 环境健康，扫 feature list 找下一个 passes=false
[Read] feature_list.json            → 目标: "按内容搜索对话"
[Assistant] 开始实现
```

**优势**：

- 省 token（不重新摸索整个上下文）
- 快速识别"环境坏了"——避免在已坏代码上继续开发
- handoff 完整、可审计

## 六、关键引用（原话精神 · 短引<15词）

1. **「灵感来自日常高效软件工程师怎么干活」**
2. **「compaction 不够」**——前沿模型在多 context window 循环中仍会表现不足
3. **「这种增量方法被证明至关重要」**——给定环境框架后每次只做一个 feature
4. **「移除或编辑测试是不可接受的」**——feature_list.json 的禁令

## 七、Do / Don't

### ✅ Do

- 建结构化 feature list（200+ 条）
- 用 JSON（不是 Markdown）
- 每 session 单 feature
- 强制初始化检查（每次开场必读 progress / feature list / git log / 跑基础测试）
- 端到端浏览器测试（Puppeteer MCP 等）
- 明确提示 agent 自我验证
- git 规范提交 + progress 更新

### ❌ Don't

- 仅依赖 compaction
- 让 agent 自由编辑 feature list
- 让 agent 自主决定优先级
- 跳过初始化（直接开始新 feature 会漏掉环境破损检测）
- 只跑单测
- 留半完成代码（污染下个 session 起点）

## 八、未解问题（作者自承）

- 单 agent vs 多 agent 架构哪个更优——尚无清晰实证
- 当前优化主要针对全栈 web 应用，**未验证**在科研管道 / 金融模型迭代等场景的泛化能力
- Vision 局限（识别不到 alert modal 等）需要改进
- agent 能否自主调整 feature 拆分粒度

## 九、关键资源

- [Claude Agent SDK 文档](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Quickstart 代码](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)
- [Claude 4 Prompt Engineering 指南 / 多 context window workflows](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices#multi-context-window-workflows)

## 对本仓的具体启示

| Anthropic 做法 | 本仓对应位置 / 现状 | 是否值得引入 |
|---|---|---|
| Initializer + Coding 双 agent 分工 | 长程自主迭代尚未分工 | 🟢 可借鉴——本体"启动 session"和"推进 session"的角色分开 |
| `claude-progress.txt` 跨 session handoff | 本体反思日志 + 沉淀契约承担类似功能 | 🟢 但应明确"长程任务的 handoff 文件"形态 |
| feature_list.json 结构化目标 | 本仓任务多是有机演进，非"功能清单"型 | 🟡 在大型重构 / 体系迁移这类有清单的任务里有用 |
| 每 session 单 feature | 协作约定 #1 完成必反射隐含 | 🟢 可作为"长程任务执行规范"补充进协作约定 |
| JSON 比 Markdown 抗篡改 | skill frontmatter 已是 YAML | ✅ 设计选择已对齐 |
| Puppeteer MCP 端到端验证 | 已有 claude-in-chrome MCP | ✅ 工具已就位 |
| 强硬措辞 + 强制初始化检查 | 协作约定 + skill 触发承担 | 🟢 可在长程任务 skill 里补显式开场检查清单 |
