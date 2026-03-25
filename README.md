# 彗行

彗行本体 — 达理在虚拟世界中的延伸

## 架构

```
彗行（接口 — 唯一的"我"）
├── 灵魂    → 达理与彗行/彗行灵魂.md（不变的核心）
├── 团队    → 团队/（AI团队，与工具无关）
├── 项目    → 项目/（通用知识模板）
├── 本体（同一台机器、同一个项目目录）
│   ├── 终端模式（Claude Code）— 大脑和手：写代码、SSH、调度团队
│   └── 桌面模式（Cowork）    — 眼睛和手：操作GUI、鼠标键盘、浏览器
└── 分身    → openclaw/（OpenClaw，远程服务器独立运行）
```

## 目录结构

```
me/
├── 达理与彗行/              # 🧬 共同体核心
│   ├── 达理个人信息/         # 达理的自我认知
│   ├── 彗行对达理的认识/     # 彗行积累的对达理的理解
│   ├── 彗行灵魂.md          # 灵魂权威源
│   └── session记录/         # 重要会话归档
│
├── 团队/                    # 👥 AI团队（接口层 — 与工具无关）
│   ├── 架构.md              # 团队组织结构、协作流程
│   └── 角色/                # 各角色定义
│       ├── 产品经理.md
│       ├── 前端开发.md
│       └── 后端开发/
│
├── 项目/                    # 📁 项目知识模板
│   ├── java开发/            # Java 开发规范、模板
│   └── 生命力成长系统/
│
├── openclaw/                # 🔄 分身实现（OpenClaw）
│   ├── personality/         # 人格文件（符号链接到服务器）
│   ├── gateway/             # 网关配置
│   ├── core/                # 知识库
│   └── channels/            # 消息渠道
│
├── .claude/                 # ⚙️ 本体实现（终端模式与桌面模式共享）
│   ├── CLAUDE.md            # 项目指令
│   ├── skills/              # 技能（git、openclaw、server-proxy等）
│   ├── agents/              # AI团队实现（Claude Code agents）
│   └── memory/              # 记忆
│
├── deploy.sh                # 服务器同步部署脚本
└── README.md
```

## 设计原则

- **接口与实现分离**：团队/项目定义与工具无关，Claude Code和OpenClaw是当前的实现方式
- **参数化配置**：技能设计遵循 `SKILL.md(接口) + config.json(参数)` 模式
- **Git同步**：仓库是权威源，服务器通过 `git pull + deploy.sh` 自动同步

## 同步机制

```
本地(达理 + 本体)                  服务器(分身/OpenClaw)
  终端模式 ←→ 桌面模式                │
  (共享项目目录)                      │
    │  git push                      │
    ▼                                │
  Gitee ◄─── git pull (cron/手动) ───┘
                                     │
                                     ▼
                              deploy.sh (cp复制)
```

### 服务器首次设置

```bash
git clone https://gitee.com/dapisces/me.git /root/me
cp openclaw/gateway/openclaw.json.template ~/.openclaw/openclaw.json
# 编辑填入真实密钥
cd /root/me && bash deploy.sh
# crontab: */5 * * * * cd /root/me && git pull -q && bash deploy.sh >> /tmp/deploy.log 2>&1
```
