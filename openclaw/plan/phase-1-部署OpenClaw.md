# Phase 1：部署OpenClaw

## 目标
在阿里云服务器上部署OpenClaw框架，让彗行的"躯体"先跑起来。

## 服务器选型

| 方案 | 配置 | 月费用(约) | 说明 |
|------|------|-----------|------|
| **推荐** | 2核4G, 40G SSD, 3M带宽 | ¥100-150 | OpenClaw官方最低要求2G内存，4G留有余量 |

操作系统：Ubuntu 22.04 LTS

## 部署步骤

### 1. 服务器基础配置（彗行远程操作）
```bash
# 创建专用用户
adduser huixing
# 安装 Docker
curl -fsSL https://get.docker.com | sh
# 安装 Node.js 20+
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt-get install -y nodejs
# 安全加固
ufw allow 22,80,443/tcp
ufw enable
```

### 2. 安装OpenClaw
```bash
# 全局安装
npm install -g openclaw
# 或使用 Docker（推荐）
docker pull openclaw/openclaw:latest
```

### 3. 配置Claude API
```yaml
# config.yaml
providers:
  - name: anthropic
    api_key: ${ANTHROPIC_API_KEY}
    models:
      - claude-haiku-4-5    # 日常对话，低成本
      - claude-sonnet-4-6   # 复杂任务
      - claude-opus-4-6     # 深度思考（慎用，费用高）
    default: claude-haiku-4-5

# 模型路由策略：
# - 日常闲聊/提醒 → haiku（最便宜）
# - 代码/分析/规划 → sonnet
# - 重大决策/深度思考 → opus（需达理确认后调用）
```

### 4. 验证部署
- OpenClaw进程稳定运行
- 能通过API与Claude正常通信
- 日志系统正常记录

## 费用预估

| 项目 | 月费 |
|------|------|
| 阿里云ECS | ¥100-150 |
| Claude API（haiku为主） | ¥100-150 |
| **合计** | **¥200-300** |

以haiku为主力模型可以大幅降低API成本，日均30次交互约$0.005/次。

## 完成标准
- [ ] 服务器购买并完成基础环境配置
- [ ] OpenClaw成功安装并启动
- [ ] Claude API配置完成，能正常调用
- [ ] 基础日志和监控就位
