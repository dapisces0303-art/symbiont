# 钉钉渠道 - 桥接服务

OpenClaw不内置钉钉支持，通过自研桥接服务实现。

## 架构

```
钉钉用户 ──(Stream WebSocket)──→ 桥接服务 ──(openclaw agent CLI)──→ OpenClaw Agent
    ↑                                │                                      │
    └──(sessionWebhook POST)─────────┘←──────(JSON stdout解析)──────────────┘
```

## 钉钉应用信息

| 项目 | 值 |
|------|-----|
| clientId | `dingjravmscqn28k6ghv` |
| clientSecret | `OiEmVsZJA-4_RcRXI0N7AWCIEs4DGofw2a50CMD09ebTsgXkVViPUuntav58hUsj` |
| 消息模式 | Stream（WebSocket长连接，不需要公网回调地址） |
| npm依赖 | `dingtalk-stream` + `axios` |

## 服务器文件

```
/root/dingtalk-bridge/
├── index.js           # 桥接服务主程序
├── package.json
└── node_modules/

/etc/systemd/system/dingtalk-bridge.service   # systemd服务
```

## 运维命令

```bash
systemctl status dingtalk-bridge       # 查看状态
systemctl restart dingtalk-bridge      # 重启
systemctl stop dingtalk-bridge         # 停止
journalctl -u dingtalk-bridge -f       # 实时日志
```

## 工作流程

1. `dingtalk-stream` SDK 通过WebSocket接收钉钉机器人消息
2. 桥接服务调用 `openclaw agent --message "消息" --to "dingtalk:userId" --json --log-level silent`
3. 解析返回JSON，提取 `result.payloads[].text` 作为纯文本回复
4. 通过钉钉 `sessionWebhook` POST回复给用户

## 钉钉开放平台配置

1. 登录 [open.dingtalk.com](https://open.dingtalk.com)
2. 创建企业内部应用
3. 开启"机器人"能力
4. 消息接收模式选择 **Stream模式**

## systemd 服务定义

```ini
[Unit]
Description=DingTalk Bridge for OpenClaw
After=network.target openclaw.service

[Service]
Type=simple
User=root
WorkingDirectory=/root/dingtalk-bridge
Environment=NODE_OPTIONS=--max-old-space-size=256
ExecStart=/usr/bin/node index.js
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## 限制

- 仅支持**被动回复**（用户先发消息），暂不支持主动推送
- 回复超时限制120秒（execFile timeout）
- 不走OpenClaw的session管理，每次调用独立agent run
- 不支持图片/文件等富媒体消息，仅纯文本

## 后续改进方向

- 接入OpenClaw Gateway WebSocket API替代CLI调用，实现session持续
- 支持主动推送（通过钉钉API发送消息）
- 支持Markdown格式回复
- 支持群聊@机器人
