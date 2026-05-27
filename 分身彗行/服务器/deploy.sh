#!/bin/bash
# ============================================================
# 彗行同步部署脚本（归位于 分身彗行/服务器/）
# 用途：在服务器上执行，将 git repo 中的文件部署到 OpenClaw 运行位置
# 使用：cd /root/me && git pull && bash 分身彗行/服务器/deploy.sh
# ============================================================

set -e

# 本脚本位于 <repo>/分身彗行/服务器/，上溯两级即仓库根
REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
OPENCLAW_HOME="$HOME/.openclaw"
WORKSPACE="$OPENCLAW_HOME/workspace"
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
mkdir -p "$WORKSPACE"

# ---- 同步人格文件 ----
# 一处维护原则：本体是单一权威源，workspace 文件由本脚本「构建时组装/复制」生成。
# OpenClaw bootstrap 加载物理文件、不能跨文件 include，故在部署期物化，杜绝手抄漂移。
# 注意：OpenClaw 会静默忽略指向 workspace 外部的符号链接，必须用 cp（不能 symlink）。
log "同步人格文件（构建时组装）..."
PERSONALITY_DIR="$REPO_DIR/分身彗行/人格"

# 写入前先检查全部源文件存在，缺失即中止（set -e 友好），避免生成残缺的灵魂
require_file() {
    [ -f "$1" ] || { warn "源文件缺失，中止部署: $1"; exit 1; }
}

# 内容变化才写（减少无谓 mtime 变化）
write_if_changed() {
    local dst="$1"; local tmp="$2"
    if ! diff -q "$tmp" "$dst" &>/dev/null; then
        mv "$tmp" "$dst"; log "  $(basename "$dst") 已更新"
    else
        rm -f "$tmp"; log "  $(basename "$dst") 无变化"
    fi
}

# 分身 workspace 是单文件环境：本体侧文件内的同目录下钻链接 [文字](现状.md)
# 在此失效。扁平化为纯文字（保留 http(s):// 外链），避免死链残留污染世界标准
# persona。信息无损：画像/灵魂信息自包含在正文文字，下钻仅本体侧深读入口。
flatten_md_links() {
    perl -i -pe 's/\[([^\]]+)\]\((?!https?:\/\/)[^)]+\)/$1/g' "$1"
}

copy_file() {  # 单源复制 + 链接扁平化（dst 内容 = src，单一权威源）
    local src="$1"; local dst="$2"
    require_file "$src"
    local tmp; tmp="$(mktemp)"; cat "$src" > "$tmp"
    flatten_md_links "$tmp"
    write_if_changed "$dst" "$tmp"
}

# SOUL.md = [本体核心 彗行/SOUL.md] + [分身特化 SOUL.特化.md] 组装
#   本体核心是唯一权威源；这里只拼接，不复制核心内容 → 结构上杜绝漂移
require_file "$REPO_DIR/彗行/SOUL.md"
require_file "$PERSONALITY_DIR/SOUL.特化.md"
SOUL_TMP="$(mktemp)"
{
    echo "<!-- 本文件由 deploy.sh 组装：彗行/SOUL.md（本体核心·权威源）+ 分身彗行/人格/SOUL.特化.md（分身特化）。"
    echo "     勿在服务器直接编辑；改核心改本体 彗行/SOUL.md，改分身特化改 SOUL.特化.md，git push 后下次 deploy 生效。 -->"
    echo ""
    cat "$REPO_DIR/彗行/SOUL.md"
    echo ""
    cat "$PERSONALITY_DIR/SOUL.特化.md"
} > "$SOUL_TMP"
flatten_md_links "$SOUL_TMP"
write_if_changed "$WORKSPACE/SOUL.md" "$SOUL_TMP"

# USER.md 单一权威源 = 本体 达理/USER.md（不再在分身侧手抄一份达理画像）
copy_file "$REPO_DIR/达理/USER.md"          "$WORKSPACE/USER.md"

# 分身特化文件（无本体副本，分身/OpenClaw 独有）
copy_file "$PERSONALITY_DIR/IDENTITY.md"    "$WORKSPACE/IDENTITY.md"
copy_file "$PERSONALITY_DIR/HEARTBEAT.md"   "$WORKSPACE/HEARTBEAT.md"

# MEMORY.md：不由本脚本管理（不 cp、不清空）。
#   分身的运行时记忆归分身（服务器侧 OpenClaw 自有），由本体定期巡检、值得沉淀的
#   直接写回权威源（达理/USER.md / 本体协作框架/自省/协作约定.md / 彗行/SOUL.md），类比项目彗行 toSelf/。
#   故本仓库理论上不维护 分身彗行/人格/MEMORY.md，deploy 也绝不覆盖服务器上的运行时记忆。

# ---- 同步 systemd 服务文件（复制，因为 systemd 不支持符号链接）----
log "同步 systemd 服务文件..."
GATEWAY_DIR="$REPO_DIR/分身彗行/openclaw/网关"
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

if [ "$NEED_RELOAD" = true ]; then
    log "重新加载 systemd..."
    systemctl daemon-reload
fi

# ---- 同步彗行展示页 nginx 配置 ----
log "同步 nginx 配置..."
NGINX_CONF_DIR="/etc/nginx/conf.d"
NGINX_NEED_RELOAD=false
sync_nginx_conf() {
    local src="$1"; local name="$2"
    if [ -f "$src" ] && [ -d "$NGINX_CONF_DIR" ]; then
        if ! diff -q "$src" "$NGINX_CONF_DIR/$name" &>/dev/null; then
            cp "$src" "$NGINX_CONF_DIR/$name"
            log "  $name 已更新"
            NGINX_NEED_RELOAD=true
        else
            log "  $name 无变化"
        fi
    fi
}
sync_nginx_conf "$REPO_DIR/分身彗行/服务器/nginx-huixing.conf"  "huixing.conf"
sync_nginx_conf "$REPO_DIR/分身彗行/服务器/nginx-symbiont.conf" "symbiont.conf"
if [ "$NGINX_NEED_RELOAD" = true ]; then
    log "reload nginx..."
    nginx -s reload 2>/dev/null || systemctl reload nginx 2>/dev/null
fi

# ---- 同步彗行展示页 HTML ----
log "同步彗行展示页 HTML..."
HUIXING_WEB_DIR="/var/www/huixing"
if [ -d "$REPO_DIR/html" ]; then
    mkdir -p "$HUIXING_WEB_DIR"
    # rsync 只传变化文件，保持 nginx 用户可读
    rsync -a --delete "$REPO_DIR/html/" "$HUIXING_WEB_DIR/"
    chmod -R o+rX "$HUIXING_WEB_DIR"
    log "  HTML 文件已同步到 $HUIXING_WEB_DIR"
else
    warn "html/ 目录不存在，跳过展示页同步"
fi

# ---- 刷新展示页数据 ----
if [ -f "$REPO_DIR/html/generate.py" ]; then
    log "刷新展示页数据 (generate.py)..."
    cd "$REPO_DIR" && python3 html/generate.py && log "  data.json 已刷新" || warn "  generate.py 执行失败"
    if [ -f "$REPO_DIR/html/data.json" ]; then
        cp "$REPO_DIR/html/data.json" "$HUIXING_WEB_DIR/data.json"
        log "  data.json 已同步到 $HUIXING_WEB_DIR"
    fi
fi

# ---- 同步 Symbiont 开源项目 ----
log "同步 Symbiont..."
SYMBIONT_WEB_DIR="/var/www/symbiont"
if [ -d "$REPO_DIR/symbiont" ]; then
    mkdir -p "$SYMBIONT_WEB_DIR"
    rsync -a --delete "$REPO_DIR/symbiont/" "$SYMBIONT_WEB_DIR/"
    chmod -R o+rX "$SYMBIONT_WEB_DIR"
    log "  Symbiont 已同步到 $SYMBIONT_WEB_DIR"
fi

# ---- 完成 ----
echo ""
log "部署完成！"
echo ""
log "如需重启服务："
log "  systemctl restart openclaw"
log "  nginx -s reload  (展示页)"
