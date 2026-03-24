# 彗行

彗行本体 — 达理在虚拟世界中的延伸

## 目录结构

```
me/
├── 达理与彗行/              # 达理与彗行的共同体
│   ├── 达理个人信息/         # 达理的自我认知
│   ├── 彗行对达理的认识/     # 彗行通过交流积累的对达理的理解
│   ├── 彗行灵魂.md          # 灵魂权威源
│   └── session记录/         # 重要会话的归档记录
├── claudecode/              # Claude Code 配置体系
│   ├── agents/              # AI团队角色（后端、前端、产品经理）
│   └── projects/            # 项目模板和成长系统
├── openclaw/                # OpenClaw 自主能力基础设施
│   ├── core/                # 知识库（能力体系、定时任务、心跳、多Agent）
│   ├── channels/            # 消息渠道（钉钉桥接）
│   ├── personality/         # 彗行人格源文件（分身继承）
│   ├── gateway/             # 网关配置（service、模板）
│   └── plan/                # 实施计划
├── .claude/                 # Claude Code 项目配置
│   ├── CLAUDE.md            # 项目指令
│   ├── memory/              # 彗行记忆
│   └── skills/              # 自研技能（commit、openclaw、claudecode、server-proxy）
└── deploy.sh                # 服务器同步部署脚本
```

## 同步机制

本仓库是彗行本体与分身之间的同步桥梁，基于 Git 天然的版本控制能力实现。

```
本地(达理/本体)                   服务器(分身/OpenClaw)
    │                                │
    │  git push                      │
    ▼                                │
  Gitee ◄─── git pull (cron/手动) ───┘
                                     │
                                     ▼
                              deploy.sh (符号链接)
                                     │
                    ┌────────────────┼────────────────┐
                    ▼                ▼                ▼
            ~/.openclaw/      ~/.openclaw/       systemd
            workspace/        openclaw.json      services
```

### 服务器首次设置

```bash
# 1. 克隆仓库
git clone https://gitee.com/dapisces/me.git /root/me

# 2. 从模板创建配置（填入真实密钥）
cd /root/me
cp openclaw/gateway/openclaw.json.template ~/.openclaw/openclaw.json
# 编辑 ~/.openclaw/openclaw.json，替换所有 ${...} 占位符

# 3. 首次部署
bash deploy.sh

# 4. 设置定时同步（每5分钟）
crontab -e
# 添加：*/5 * * * * cd /root/me && git pull -q && bash deploy.sh >> /tmp/deploy.log 2>&1
```

### 敏感信息处理

- `openclaw.json` 含密钥，不入 git，用 `.template` 模板替代
- 服务器上的 `~/.openclaw/openclaw.json` 手动维护，含真实密钥
- `.env` 文件、`settings.local.json` 等均已 gitignore
