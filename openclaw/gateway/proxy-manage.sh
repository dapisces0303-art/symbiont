#!/bin/bash
# 彗行服务器代理管理脚本
# 用途：管理服务器上的mihomo代理服务，让OpenClaw能访问海外搜索引擎
#
# 使用方式：
#   ./proxy-manage.sh status    # 查看代理状态
#   ./proxy-manage.sh restart   # 重启代理
#   ./proxy-manage.sh update    # 更新订阅配置
#   ./proxy-manage.sh test      # 测试代理连通性
#   ./proxy-manage.sh logs      # 查看代理日志

SERVER="39.98.60.193"
SSH_PASS="yqyzjy_2023"
SSH_CMD="sshpass -p '$SSH_PASS' ssh -o StrictHostKeyChecking=no root@$SERVER"
CLASH_SUB_URL="https://www.c7sugkhg556.org/kgcclmdl/EnBTSeEbUyAM4y3jdp34eRjqsoZcs32Wi0IbtV6eYsK4XUZzy7MGvGbK8hQ4nEu2?b2m4=1"

case "${1:-status}" in
  status)
    echo "=== Mihomo代理状态 ==="
    eval $SSH_CMD "'systemctl status mihomo --no-pager | head -10'"
    echo ""
    echo "=== 代理端口监听 ==="
    eval $SSH_CMD "'ss -tlnp | grep 7890'"
    ;;

  restart)
    echo "重启mihomo..."
    eval $SSH_CMD "'systemctl restart mihomo && sleep 2 && systemctl status mihomo --no-pager | head -5'"
    ;;

  test)
    echo "=== 测试Gemini API连通性（通过代理）==="
    eval $SSH_CMD "'curl -sS --connect-timeout 10 --max-time 15 -x http://127.0.0.1:7890 \"https://generativelanguage.googleapis.com/v1beta/models?key=\$GEMINI_API_KEY\" 2>&1 | head -5'"
    echo ""
    echo "=== 测试DuckDuckGo（通过代理）==="
    eval $SSH_CMD "'curl -sS --connect-timeout 10 --max-time 15 -x http://127.0.0.1:7890 \"https://duckduckgo.com/\" 2>&1 | head -3'"
    echo ""
    echo "=== 测试直连（不走代理）==="
    eval $SSH_CMD "'curl -sS --connect-timeout 5 --max-time 10 \"https://www.baidu.com/\" 2>&1 | head -3'"
    ;;

  update)
    echo "从本机下载最新订阅配置..."
    curl -sS -A "ClashForWindows/0.20.39" "$CLASH_SUB_URL" -o /tmp/clash-config-new.yaml 2>&1
    if head -1 /tmp/clash-config-new.yaml | grep -q "MANAGED-CONFIG"; then
      echo "下载成功，上传到服务器..."
      sshpass -p "$SSH_PASS" scp -o StrictHostKeyChecking=no /tmp/clash-config-new.yaml root@$SERVER:/etc/mihomo/config.yaml
      echo "重启mihomo..."
      eval $SSH_CMD "'systemctl restart mihomo && sleep 2 && systemctl status mihomo --no-pager | head -5'"
      echo "配置已更新！"
    else
      echo "下载失败（可能被Cloudflare拦截），请检查订阅URL"
    fi
    ;;

  logs)
    eval $SSH_CMD "'journalctl -u mihomo -n 30 --no-pager'"
    ;;

  *)
    echo "用法: $0 {status|restart|test|update|logs}"
    echo "  status  - 查看代理状态"
    echo "  restart - 重启代理服务"
    echo "  test    - 测试代理连通性"
    echo "  update  - 更新Clash订阅配置"
    echo "  logs    - 查看代理日志"
    ;;
esac
