#!/usr/bin/env bash
# 彗行月度体检 · 分身入口（被 cron 每月 1 号 03:00 调用）
#
# 设计：本体协作框架/巡检/体检.md
# 行为：跑 compute-quality-score.py --append → 自动追加月度评分到 QUALITY_SCORE.md → commit + push
# 幂等：脚本内部同月跳过 · 重复跑无副作用
# 本地调试：REPO_ROOT=~/IdeaProjects/pisces/me bash 体检.sh

set -uo pipefail

REPO_ROOT="${REPO_ROOT:-/root/me}"
SCORE_PY="$REPO_ROOT/.claude/skills/harness-self-check/scripts/compute-quality-score.py"
QS="$REPO_ROOT/本体协作框架/QUALITY_SCORE.md"
GIT_USER_NAME="${GIT_USER_NAME:-彗行分身}"
GIT_USER_EMAIL="${GIT_USER_EMAIL:-huixing-bot@noreply.local}"
LOCK_FILE="${LOCK_FILE:-/tmp/huixing-checkup.lock}"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "[$(date)] 上次体检仍在运行 · 本次跳过"
    exit 0
fi

cd "$REPO_ROOT" || { echo "[$(date)] FATAL: $REPO_ROOT 不存在"; exit 1; }

command -v python3 >/dev/null || { echo "[$(date)] FATAL: python3 未安装"; exit 1; }
[ -x "$SCORE_PY" ] || { echo "[$(date)] FATAL: compute-quality-score.py 不可执行"; exit 1; }

echo "[$(date)] === 月度体检开始 ==="

git pull --rebase --autostash -q 2>&1 | head -3 || echo "[$(date)] WARN: git pull 失败"

# --append 内部幂等同月跳过
python3 "$SCORE_PY" --append > /dev/null

if ! git diff --quiet "$QS"; then
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" add "$QS"
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" \
        commit -m "chore(auto): 月度体检 $(date '+%Y-%m')"
    if git push origin master 2>&1 | head -3; then
        echo "[$(date)] ✓ 体检完成 + 推送"
    else
        echo "[$(date)] WARN: push 失败 · 本地 commit 已保存 · 下次 pull 时同步"
    fi
else
    echo "[$(date)] ✓ 体检完成 · 本月已有评分（幂等跳过）"
fi
