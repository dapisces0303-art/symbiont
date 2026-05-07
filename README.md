# 彗行

彗行本体 — 达理在虚拟世界中的延伸

## 架构

```
彗行（接口 — 唯一的"我"）
├── 灵魂      → 达理与彗行/彗行灵魂.md（不变的核心）
├── 团队      → 团队/（AI 团队，与工具无关的角色定义）
├── 开发心法   → 开发心法/（编程范式 + 项目模板，按场景分）
├── 本体（同一台机器，同一个项目目录）
│   ├── 终端模式（Claude Code）— 大脑和手：写代码、SSH、调度团队
│   └── 桌面模式（Cowork）      — 眼睛和手：操作 GUI、鼠标键盘、浏览器
└── 分身       → openclaw/（OpenClaw，远程服务器独立运行）
```

## 三层上下文定位

| 层 | 路径 | 装什么 |
|---|---|---|
| **用户级** | `~/.claude/` | 任何 AI/项目都生效：用户画像、跨语言设计自觉（design-mindset）、通用 skills（git/skill-creator 等） |
| **彗行本体** | 本仓库 `~/IdeaProjects/pisces/me/` | 彗行特有：灵魂 / 达理认知 / AI 团队 / 开发心法 / 分身实现 |
| **项目级** | 各项目自己的 `.claude/` + `claude/` | 项目特有：业务规则、协作过程文件、运维 |

## 目录结构

```
me/
├── 达理与彗行/                  # 🧬 共同体核心
│   ├── 达理个人信息/             # 达理的自我认知（权威源）
│   ├── 彗行对达理的认识/         # 彗行积累的对达理的理解
│   └── 彗行灵魂.md              # 灵魂权威源
│
├── 团队/                        # 👥 AI 团队（接口层 — 与工具无关）
│   ├── 架构.md                  # 团队组织结构、协作流程
│   ├── 星轨工程体系.md
│   └── 角色/                    # 各角色定义（产品/架构/前端/后端/测试/审查/工具研究）
│
├── 开发心法/                    # 📚 编程范式沉淀（持续迭代）
│   ├── README.md               # 顶层索引 + 沉淀触发约定 + 沉淀日志
│   ├── java后端/                # Java 后端场景（含 dev-process-management、达理式 N 篇范式）
│   └── 模板/                    # 项目初始化模板
│
├── openclaw/                    # 🔄 分身实现（OpenClaw）
│   ├── personality/            # 人格文件（SOUL / LIGHT_SOUL / IDENTITY 等）
│   ├── gateway/                # 网关配置
│   ├── core/                   # 核心机制（心跳、定时任务、多 Agent 协作）
│   └── channels/               # 消息渠道（钉钉/飞书）
│
├── .claude/                     # ⚙️ 本体实现（彗行专属，终端/桌面模式共享）
│   ├── CLAUDE.md               # 彗行本体身份 + 目录索引
│   ├── rules/                  # 彗行特有规则（self-awareness / progressive-disclosure）
│   ├── skills/                 # 彗行专属 skills（openclaw / server-proxy 等）
│   ├── agents/                 # 团队角色的 Claude Code 实现
│   └── memory/                 # 彗行长记忆（feedback_*、user_profile 摘要 等）
│
├── claude/                      # 🗒️ 达理临时记录（不入版本管理范围）
├── deploy.sh                    # 服务器同步部署脚本
└── README.md
```

## 设计原则

- **接口与实现分离**：团队/开发心法定义与工具无关，Claude Code 和 OpenClaw 是当前的实现方式
- **参数化配置**：技能设计遵循 `SKILL.md（接口） + config.json（参数）` 模式
- **一处维护**：跨项目通用的内容放用户级 `~/.claude/`，避免本体级重复
- **职责单一**：每个文件只对一类内容负责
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
cp openclaw/gateway/openclaw.json.template ~/.openclaw/openclaw.json
# 编辑填入真实密钥
cd /root/me && bash deploy.sh
# crontab: */5 * * * * cd /root/me && git pull -q && bash deploy.sh >> /tmp/deploy.log 2>&1
```
