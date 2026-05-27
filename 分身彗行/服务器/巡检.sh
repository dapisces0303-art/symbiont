#!/usr/bin/env bash
# 彗行 harness 自巡检 · 分身入口（被 cron 每天 03:00 调用）
#
# 设计：本体协作框架/巡检/index.md
# 触发：crontab 配置见仓库 README.md § 服务器首次设置
# 行为：跑 scan.py all → append 巡检日志 → 如有变化 commit + push 回 master
#
# 依赖：python3 / git（含远端 push 权限的 credential）
# 错误处理：单步失败不致命，记入日志，下次 cron 重试
# 本地调试：REPO_ROOT=~/IdeaProjects/pisces/me bash 巡检.sh

set -uo pipefail

REPO_ROOT="${REPO_ROOT:-/root/me}"
SCAN_PY="$REPO_ROOT/.claude/skills/harness-self-check/scripts/scan.py"
LOG="$REPO_ROOT/本体协作框架/巡检/巡检日志.md"
GIT_USER_NAME="${GIT_USER_NAME:-彗行分身}"
GIT_USER_EMAIL="${GIT_USER_EMAIL:-huixing-bot@noreply.local}"
LOCK_FILE="${LOCK_FILE:-/tmp/huixing-inspection.lock}"

# 并发锁：上次仍在运行则直接退出（避免 cron 重叠导致 commit 冲突）
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "[$(date)] 上次巡检仍在运行 · 本次跳过"
    exit 0
fi

# 工作目录
cd "$REPO_ROOT" || { echo "[$(date)] FATAL: $REPO_ROOT 不存在"; exit 1; }

# 依赖检查
command -v python3 >/dev/null || { echo "[$(date)] FATAL: python3 未安装"; exit 1; }
[ -x "$SCAN_PY" ] || { echo "[$(date)] FATAL: scan.py 不可执行"; exit 1; }

echo "[$(date)] === 巡检开始 ==="

# 1. pull 最新代码（避免基于过期代码扫）
git pull --rebase --autostash -q 2>&1 | head -3 || echo "[$(date)] WARN: git pull 失败 · 继续用本地版本"

# 2. 跑全扫 · append 报告（检查 exit code 避免吞掉 scan 内部错误 · reviewer 反馈）
TMP_REPORT="$(mktemp)"
if ! python3 "$SCAN_PY" all > "$TMP_REPORT"; then
    SCAN_EXIT=$?
    echo "[$(date)] ERROR: scan.py 退出码 $SCAN_EXIT · 仍 append 报告以暴露问题"
fi
cat "$TMP_REPORT" >> "$LOG"
rm -f "$TMP_REPORT"

# 3. 如有变更，commit + push 回 master
if ! git diff --quiet "$LOG"; then
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" add "$LOG"
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" \
        commit -m "chore(auto): 巡检日志 $(date '+%Y-%m-%d %H:%M')"
    if git push origin master 2>&1 | head -3; then
        echo "[$(date)] ✓ 巡检完成 + 推送"
    else
        echo "[$(date)] WARN: push 失败 · 本地 commit 已保存 · 下次 pull 时同步"
    fi
else
    echo "[$(date)] ✓ 巡检完成 · 无新发现 · 无需推送"
fi
