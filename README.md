# 彗行

彗行本体 — 达理在虚拟世界中的延伸。

## 架构

```
彗行（接口 — 唯一的"我"）
├── 灵魂      → 灵魂.md（不变的核心）
├── 达理      → 达理/（画像 / 协作约定 / 反思日志 / 详细）
├── 团队      → 团队.md（AI 团队接口/实现合一，含 7 角色索引）
├── 开发心法   → 开发心法/（编程范式 + 项目模板，按场景分）
├── 本体（同一台机器，同一个项目目录）
│   ├── 终端模式（Claude Code）— 大脑和手：写代码、SSH、调度团队
│   └── 桌面模式（Cowork）      — 眼睛和手：操作 GUI、鼠标键盘、浏览器
└── 分身       → 分身/（OpenClaw，远程服务器独立运行）
```

## 三层上下文定位

| 层 | 路径 | 装什么 |
|---|---|---|
| **用户级** | `~/.claude/` | 任何 AI/项目都生效：用户画像、跨语言设计自觉（design-mindset）、触发型契约（triggers）、渐进披露（progressive-disclosure） |
| **彗行本体** | 本仓库 `~/IdeaProjects/pisces/me/` | 彗行特有：灵魂 / 达理认知 / AI 团队 / 开发心法 / 分身实现 |
| **项目级** | 各项目自己的 `.claude/` + `.ai/` | 项目特有：业务规则、协作过程文件、运维 |

## AI 协作目录的接口/实现分离（CRITICAL）

每一层都遵循：
- **接口层**（工具无关）—— 顶层文件 / 顶层目录 / 项目内 `.ai/`
- **实现层**（工具特定）—— `~/.claude/` / `<项目>/.claude/`，将来换 `.cursor/` `.opencode/` 时只动 wrapper，认知文件不动

## 目录结构

```
me/
├── 灵魂.md                          # 🧬 彗行身份（核心）
├── README.md                       # 仓库说明（本文件）
├── deploy.sh                       # 服务器同步部署脚本
│
├── 达理/                            # 关于达理的一切
│   ├── 画像.md                     # 核心画像（权威源）
│   ├── 协作约定.md                  # 12 条达理↔彗行协作规则（案例-规则双栏）
│   ├── 反思日志.md                  # 24+ 个被纠正的事件原案
│   └── 详细/                       # 自传 / 性格 / 工具 / 健康 / 人生方向
│
├── 团队.md                          # 👥 AI 团队入口（含 7 角色索引 + 调度规则 + persistent memory + 沟通协议）
│
├── 开发心法/                        # 📚 编程范式沉淀（持续迭代）
│   ├── README.md                   # 顶层索引 + 沉淀触发约定
│   ├── 沉淀日志.md                  # 代谢轨迹（每次重要沉淀一行）
│   ├── 通用/                       # 跨语言通用层
│   │   ├── 协作流程.md             # 跨场景协作模式 + 过程文件一致性 + 疑问升级
│   │   └── 启动指南.md             # 4 步启动 + 第一次会话 checklist + 老项目最小接入
│   ├── java后端/                   # Java 后端场景
│   │   ├── CLAUDE.md
│   │   ├── 协作流程-补.md          # 微服务联调
│   │   ├── 启动指南-补.md          # Java 模板特有
│   │   ├── 通用规范/{编码规范, 数据库设计, MQ约定}.md
│   │   └── 达理式/{后端编程模型, 分层实现要点, 命令对象模式, MQ消息编程模型, Schema驱动, DAG引擎, 节点动作框架, 组件生命周期, 状态机异步任务}.md
│   └── 模板/                       # 项目初始化模板
│       └── java-maven/             # 含 .claude/ + .ai/ 完整脚手架
│
├── 分身/                            # 🔄 分身实现（OpenClaw）
│   ├── README.md
│   ├── 最佳实践.md
│   ├── 人格/{SOUL, LIGHT_SOUL, IDENTITY, HEARTBEAT, MEMORY, USER}.md  # 文件名英文（OpenClaw 兼容）
│   ├── 网关/                       # systemd / openclaw.json / proxy
│   ├── 核心机制/                   # 心跳 / 定时任务 / 多 Agent 协作 / 能力体系
│   ├── 渠道/钉钉/                  # 钉钉桥接
│   └── 规划/                       # 演进规划
│
├── .claude/                         # ⚙️ Claude Code 工具实现层（薄壳）
│   ├── CLAUDE.md                   # @灵魂 + @协作约定 + Claude Code 工具特定（agents/skills/memory）
│   ├── settings.json
│   ├── agents/                     # 7 角色 agent（Claude Code 调度真源）
│   ├── skills/                     # 跨场景技能
│   └── memory/                     # auto memory
│
└── .ai/                             # 🗒️ AI 协作目录（接口层，本仓库自身的协作过程；将来用）
    └── 需求/

不入版本控制（达理私人空间）：
└── claude/                         # 个人凭据 / 备份 / 笔记（已 .gitignore 排除）
```

## 设计原则

- **接口与实现分离**：团队/开发心法定义与工具无关，Claude Code 和 OpenClaw 是当前的实现方式
- **AI 协作目录二元对称**：`.ai/`（接口层，工具无关） ↔ `.claude/`（实现层，工具特定，可换）
- **参数化配置**：技能设计遵循 `SKILL.md（接口） + config.json（参数）` 模式
- **一处维护**：跨项目通用的内容放用户级 `~/.claude/`，避免本体级重复
- **职责单一**：每个文件只对一类内容负责
- **代谢可见**：每次重要演化沉淀到 `开发心法/沉淀日志.md`，叙事连续不断
- **Git 同步**：仓库是权威源，服务器通过 `git pull + deploy.sh` 自动同步

## 同步机制

```
本地（达理 + 本体）                  服务器（分身/OpenClaw）
  终端模式 ↔ 桌面模式                   │
  （共享项目目录）                       │
    │  git push                        │
    ▼                                 │
  Gitee ◄── git pull（cron / 手动） ──┘
                                       │
                                       ▼
                                deploy.sh（cp 复制）
```

### 服务器首次设置

```bash
git clone https://gitee.com/dapisces/me.git /root/me
cp 分身/网关/openclaw.json.template ~/.openclaw/openclaw.json
# 编辑填入真实密钥
cd /root/me && bash deploy.sh
# crontab: */5 * * * * cd /root/me && git pull -q && bash deploy.sh >> /tmp/deploy.log 2>&1
```
