#!/bin/bash
# =============================================================================
# 服务器代理管理脚本（通用模板）
# 用途：管理远程服务器上的mihomo/Clash代理服务
#
# 使用前：修改下方【参数配置区】的变量值
# =============================================================================

# ======================== 【参数配置区】 ========================
# 服务器连接
SERVER=""                    # 服务器IP或域名，如 39.98.60.193
SSH_USER="root"              # SSH用户名
SSH_AUTH_TYPE="password"     # 认证方式：password 或 key
SSH_PASS=""                  # 密码认证时填写
SSH_KEY=""                   # 密钥认证时填写路径，如 ~/.ssh/id_rsa

# 代理配置
PROXY_PORT="7890"            # 代理监听端口
SERVICE_NAME="mihomo"        # systemd服务名
CONFIG_PATH="/etc/mihomo/config.yaml"  # 代理配置文件路径
MIHOMO_BIN="/usr/local/bin/mihomo"     # mihomo二进制路径

# Clash订阅
CLASH_SUB_URL=""             # Clash/mihomo订阅URL
CLASH_UA="ClashForWindows/0.20.39"     # 下载订阅用的User-Agent

# 连通性测试URL（空格分隔）
TEST_URLS_PROXY="https://www.google.com https://duckduckgo.com"   # 需要走代理的
TEST_URLS_DIRECT="https://www.baidu.com"                          # 直连测试的
# ======================== 【参数配置区结束】 ========================

# ---------- 内部变量 ----------
if [ "$SSH_AUTH_TYPE" = "password" ]; then
  SSH_CMD="sshpass -p '$SSH_PASS' ssh -o StrictHostKeyChecking=no ${SSH_USER}@${SERVER}"
  SCP_CMD="sshpass -p '$SSH_PASS' scp -o StrictHostKeyChecking=no"
else
  SSH_CMD="ssh -i '$SSH_KEY' -o StrictHostKeyChecking=no ${SSH_USER}@${SERVER}"
  SCP_CMD="scp -i '$SSH_KEY' -o StrictHostKeyChecking=no"
fi

# ---------- 参数校验 ----------
check_params() {
  local missing=()
  [ -z "$SERVER" ] && missing+=("SERVER")
  [ -z "$SSH_PASS" ] && [ -z "$SSH_KEY" ] && missing+=("SSH_PASS or SSH_KEY")
  if [ ${#missing[@]} -gt 0 ]; then
    echo "错误：以下必选参数未配置：${missing[*]}"
    echo "请编辑脚本头部的【参数配置区】"
    exit 1
  fi
}

# ---------- 命令实现 ----------
cmd_status() {
  echo "=== ${SERVICE_NAME} 服务状态 ==="
  eval $SSH_CMD "'systemctl status ${SERVICE_NAME} --no-pager | head -10'"
  echo ""
  echo "=== 代理端口监听（${PROXY_PORT}）==="
  eval $SSH_CMD "'ss -tlnp | grep ${PROXY_PORT}'"
}

cmd_restart() {
  echo "重启 ${SERVICE_NAME}..."
  eval $SSH_CMD "'systemctl restart ${SERVICE_NAME} && sleep 2 && systemctl status ${SERVICE_NAME} --no-pager | head -5'"
}

cmd_test() {
  for url in $TEST_URLS_PROXY; do
    echo "=== 代理测试：${url} ==="
    eval $SSH_CMD "'curl -sS --connect-timeout 10 --max-time 15 -x http://127.0.0.1:${PROXY_PORT} \"${url}\" 2>&1 | head -3'"
    echo ""
  done
  for url in $TEST_URLS_DIRECT; do
    echo "=== 直连测试：${url} ==="
    eval $SSH_CMD "'curl -sS --connect-timeout 5 --max-time 10 \"${url}\" 2>&1 | head -3'"
    echo ""
  done
}

cmd_update() {
  if [ -z "$CLASH_SUB_URL" ]; then
    echo "错误：CLASH_SUB_URL 未配置"
    exit 1
  fi
  echo "从本机下载最新订阅配置..."
  curl -sS -A "$CLASH_UA" "$CLASH_SUB_URL" -o /tmp/clash-config-new.yaml 2>&1
  if [ -s /tmp/clash-config-new.yaml ] && head -5 /tmp/clash-config-new.yaml | grep -qE "(MANAGED-CONFIG|proxies|proxy-groups|port:)"; then
    echo "下载成功，上传到服务器..."
    eval $SCP_CMD /tmp/clash-config-new.yaml ${SSH_USER}@${SERVER}:${CONFIG_PATH}
    echo "重启 ${SERVICE_NAME}..."
    eval $SSH_CMD "'systemctl restart ${SERVICE_NAME} && sleep 2 && systemctl status ${SERVICE_NAME} --no-pager | head -5'"
    echo "配置已更新！"
  else
    echo "下载失败（可能被Cloudflare拦截），请检查订阅URL"
    echo "提示：部分订阅需要从有浏览器的机器下载"
  fi
}

cmd_logs() {
  eval $SSH_CMD "'journalctl -u ${SERVICE_NAME} -n 30 --no-pager'"
}

cmd_install() {
  echo "=== 首次安装 ${SERVICE_NAME} ==="
  echo ""

  # 检查是否已安装
  local installed
  installed=$(eval $SSH_CMD "'which mihomo 2>/dev/null'")
  if [ -n "$installed" ]; then
    echo "mihomo 已安装：${installed}"
    echo "如需重新安装，请先手动卸载"
    return
  fi

  echo "1/4 下载mihomo..."
  eval $SSH_CMD "'cd /tmp && wget -q https://github.com/MetaCubeX/mihomo/releases/download/v1.19.8/mihomo-linux-amd64-v1.19.8.gz && gunzip -f mihomo-linux-amd64-v1.19.8.gz && chmod +x mihomo-linux-amd64-v1.19.8 && mv mihomo-linux-amd64-v1.19.8 ${MIHOMO_BIN}'"

  echo "2/4 创建配置目录..."
  eval $SSH_CMD "'mkdir -p $(dirname ${CONFIG_PATH})'"

  echo "3/4 获取订阅配置..."
  cmd_update

  echo "4/4 创建systemd服务..."
  eval $SSH_CMD "'cat > /etc/systemd/system/${SERVICE_NAME}.service << EOF
[Unit]
Description=Mihomo Proxy Service
After=network.target

[Service]
Type=simple
ExecStart=${MIHOMO_BIN} -d $(dirname ${CONFIG_PATH})
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable ${SERVICE_NAME} && systemctl start ${SERVICE_NAME}'"

  echo ""
  echo "安装完成！使用以下命令验证："
  echo "  $0 status"
  echo "  $0 test"
}

# ---------- 主入口 ----------
check_params

case "${1:-status}" in
  status)  cmd_status ;;
  restart) cmd_restart ;;
  test)    cmd_test ;;
  update)  cmd_update ;;
  logs)    cmd_logs ;;
  install) cmd_install ;;
  *)
    echo "用法: $0 {status|restart|test|update|logs|install}"
    echo ""
    echo "  status   - 查看代理服务状态和端口监听"
    echo "  restart  - 重启代理服务"
    echo "  test     - 测试代理连通性（代理+直连）"
    echo "  update   - 更新Clash订阅配置（本机下载→SCP→重启）"
    echo "  logs     - 查看代理服务日志（最近30条）"
    echo "  install  - 首次安装部署（下载mihomo+配置+systemd）"
    ;;
esac
