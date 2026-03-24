#!/bin/bash
# ============================================================
# 彗行同步部署脚本
# 用途：在服务器上执行，将 git repo 中的文件部署到 OpenClaw 运行位置
# 使用：cd /root/me && git pull && bash deploy.sh
# ============================================================

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
OPENCLAW_HOME="$HOME/.openclaw"
WORKSPACE="$OPENCLAW_HOME/workspace"
WORKSPACE_LIGHT="$OPENCLAW_HOME/workspace-light"
SYSTEMD_DIR="/etc/systemd/system"

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[deploy]${NC} $1"; }
warn() { echo -e "${YELLOW}[warn]${NC} $1"; }

# ---- 检查前置条件 ----
if [ ! -f "$OPENCLAW_HOME/openclaw.json" ]; then
    warn "未找到 $OPENCLAW_HOME/openclaw.json"
    warn "首次部署请手动从 openclaw.json.template 创建并填入密钥"
fi

# ---- 确保目标目录存在 ----
mkdir -p "$WORKSPACE" "$WORKSPACE_LIGHT"

# ---- 同步人格文件（复制方式）----
# 注意：OpenClaw 会静默忽略指向 workspace 外部的符号链接，必须用 cp
log "同步人格文件..."
PERSONALITY_DIR="$REPO_DIR/openclaw/personality"

copy_file() {
    local src="$1"
    local dst="$2"
    if [ -f "$src" ]; then
        if ! diff -q "$src" "$dst" &>/dev/null; then
            cp "$src" "$dst"
            log "  $(basename "$dst") 已更新"
        else
            log "  $(basename "$dst") 无变化"
        fi
    else
        warn "  源文件不存在: $src"
    fi
}

copy_file "$PERSONALITY_DIR/SOUL.md"      "$WORKSPACE/SOUL.md"
copy_file "$PERSONALITY_DIR/IDENTITY.md"  "$WORKSPACE/IDENTITY.md"
copy_file "$PERSONALITY_DIR/USER.md"      "$WORKSPACE/USER.md"
copy_file "$PERSONALITY_DIR/HEARTBEAT.md" "$WORKSPACE/HEARTBEAT.md"
copy_file "$PERSONALITY_DIR/MEMORY.md"    "$WORKSPACE/MEMORY.md"
copy_file "$PERSONALITY_DIR/LIGHT_SOUL.md" "$WORKSPACE_LIGHT/SOUL.md"

# ---- 同步 systemd 服务文件（复制，因为 systemd 不支持符号链接）----
log "同步 systemd 服务文件..."
GATEWAY_DIR="$REPO_DIR/openclaw/gateway"
NEED_RELOAD=false

sync_service() {
    local src="$1"
    local name="$(basename "$1")"
    if [ -f "$src" ]; then
        if ! diff -q "$src" "$SYSTEMD_DIR/$name" &>/dev/null; then
            cp "$src" "$SYSTEMD_DIR/$name"
            log "  $name 已更新"
            NEED_RELOAD=true
        else
            log "  $name 无变化"
        fi
    fi
}

sync_service "$GATEWAY_DIR/openclaw.service"
sync_service "$GATEWAY_DIR/dingtalk-bridge.service"

if [ "$NEED_RELOAD" = true ]; then
    log "重新加载 systemd..."
    systemctl daemon-reload
fi

# ---- 同步钉钉桥接代码 ----
if [ -d "$REPO_DIR/openclaw/channels/dingtalk" ]; then
    log "同步钉钉桥接..."
    mkdir -p /root/dingtalk-bridge
    # 只同步 index.js（node_modules 不动）
    cp "$REPO_DIR/openclaw/channels/dingtalk/index.js" /root/dingtalk-bridge/index.js 2>/dev/null || true
fi

# ---- 完成 ----
echo ""
log "部署完成！"
echo ""
log "如需重启服务："
log "  systemctl restart openclaw"
log "  systemctl restart dingtalk-bridge"
