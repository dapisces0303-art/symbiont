---
name: server-proxy
description: "服务器代理配置通用技能。在国内服务器上配置翻墙代理，让服务访问海外API/搜索引擎。涵盖代理软件安装、订阅配置、systemd服务管理、应用集成。当需要在服务器上配置代理、排查代理问题、更新订阅时触发。"
disable-model-invocation: true
---

# 服务器代理配置通用技能

## 适用场景
- 国内服务器需要访问海外服务（Google、OpenAI、Claude API、搜索引擎等）
- 应用程序需要通过代理访问被GFW封锁的API
- 代理订阅更新、故障排查

## 参数定义

### 必选参数
| 参数 | 说明 | 示例 |
|------|------|------|
| `SERVER` | 目标服务器地址 | `39.98.60.193` |
| `SSH_USER` | SSH用户名 | `root` |
| `SSH_AUTH` | SSH认证方式 | `password:xxx` 或 `key:~/.ssh/id_rsa` |
| `PROXY_PORT` | 代理监听端口 | `7890` |
| `CLASH_SUB_URL` | Clash/mihomo订阅URL | `https://xxx/sub?token=xxx` |

### 可选参数
| 参数 | 说明 | 默认值 |
|------|------|--------|
| `PROXY_SOFTWARE` | 代理软件 | `mihomo`（推荐，Clash Meta继任者） |
| `BIND_ADDR` | 监听地址 | `127.0.0.1`（仅本机） |
| `CONFIG_PATH` | 代理配置文件路径 | `/etc/mihomo/config.yaml` |
| `SERVICE_NAME` | systemd服务名 | `mihomo` |
| `TEST_URLS` | 连通性测试URL列表 | Google、DuckDuckGo |

## 实例配置

当前已部署实例的参数配置见：[instances/openclaw-server.env](instances/openclaw-server.env)

## 部署流程

### 1. 安装代理软件（mihomo）
```bash
# 下载mihomo二进制
wget https://github.com/MetaCubeX/mihomo/releases/download/v1.19.8/mihomo-linux-amd64-v1.19.8.gz
gunzip mihomo-linux-amd64-v1.19.8.gz
chmod +x mihomo-linux-amd64-v1.19.8
mv mihomo-linux-amd64-v1.19.8 /usr/local/bin/mihomo

# 创建配置目录
mkdir -p /etc/mihomo
```

### 2. 获取订阅配置
```bash
# 注意：部分订阅URL被Cloudflare保护，服务器可能无法直接下载
# 方案A：服务器直接下载
curl -sS -A "ClashForWindows/0.20.39" "$CLASH_SUB_URL" -o $CONFIG_PATH

# 方案B：本机下载后SCP传输（绕过Cloudflare JS验证）
curl -sS -A "ClashForWindows/0.20.39" "$CLASH_SUB_URL" -o /tmp/clash-config.yaml
scp /tmp/clash-config.yaml $SSH_USER@$SERVER:$CONFIG_PATH
```

### 3. 创建systemd服务
```ini
[Unit]
Description=Mihomo Proxy Service
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/mihomo -d /etc/mihomo
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable mihomo
systemctl start mihomo
```

### 4. 应用集成
在需要使用代理的应用的环境变量中配置：

```bash
# systemd service中添加
Environment=HTTPS_PROXY=http://127.0.0.1:$PROXY_PORT
Environment=NO_PROXY=localhost,127.0.0.1
```

## 关键注意事项（CRITICAL）

### HTTPS_PROXY vs HTTP_PROXY
- **只能设 `HTTPS_PROXY`，绝对不能设 `HTTP_PROXY`**
- 原因：`HTTP_PROXY` 会拦截本地 HTTP 连接（如 WebSocket `ws://`），导致本地服务间通信被代理劫持
- `HTTPS_PROXY` 只影响 HTTPS 出站请求，不会干扰本地 HTTP/WS 通信
- 这是一个非常隐蔽的坑，症状是本地服务莫名断连

### 订阅下载被拦截
- 很多机场订阅URL使用 Cloudflare 保护，服务器 curl 会收到 JS 验证页面
- 解决：从本机（有浏览器环境）下载后 SCP 到服务器
- User-Agent 建议：`ClashForWindows/0.20.39`

### 代理端口不要暴露到公网
- `BIND_ADDR` 保持 `127.0.0.1`，只允许本机访问
- 如果其他机器需要用，走 SSH 隧道或内网

## 管理脚本模板

技能自带管理脚本模板：[templates/proxy-manage.sh](templates/proxy-manage.sh)

使用方式：
```bash
# 复制模板到实际位置
cp templates/proxy-manage.sh /path/to/project/proxy-manage.sh

# 编辑参数（脚本头部的变量区）
vim proxy-manage.sh

# 执行
./proxy-manage.sh status    # 查看状态
./proxy-manage.sh restart   # 重启代理
./proxy-manage.sh test      # 测试连通性
./proxy-manage.sh update    # 更新订阅
./proxy-manage.sh logs      # 查看日志
./proxy-manage.sh install   # 首次安装部署
```

## 故障排查

| 现象 | 原因 | 解决 |
|------|------|------|
| curl 超时 | 代理未启动或端口错误 | `systemctl status $SERVICE_NAME` |
| 返回 Cloudflare 页面 | 订阅URL需要JS验证 | 从本机下载后SCP |
| 本地WebSocket断连 | 设了HTTP_PROXY | 只保留HTTPS_PROXY |
| 代理启动失败 | 配置文件格式错误 | 检查yaml格式，重新下载订阅 |
| 部分网站不通 | 订阅节点失效 | `./proxy-manage.sh update` 更新订阅 |
