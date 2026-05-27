#!/usr/bin/env bash
# 彗行主动呼吸 · 分身入口（建议被 cron 每周日 04:00 调用）
#
# 设计：本体协作框架/演进.md § 2.1 摄入环节
# 行为：跑 breathe.py → 生成草稿到 学习参考/世界呼吸/<date>-draft.md → 如有变化 commit + push
# 注意：草稿不替达理决断 · 达理审完后去 -draft 后缀转正 + 补反哺动作
#
# 依赖：python3（仅 stdlib）/ git
# 错误处理：单步失败不致命，下次 cron 重试
# 本地调试：REPO_ROOT=~/IdeaProjects/pisces/me bash 呼吸.sh

set -uo pipefail

REPO_ROOT="${REPO_ROOT:-/root/me}"
BREATHE_PY="$REPO_ROOT/.claude/skills/harness-self-check/scripts/breathe.py"
GIT_USER_NAME="${GIT_USER_NAME:-彗行分身}"
GIT_USER_EMAIL="${GIT_USER_EMAIL:-huixing-bot@noreply.local}"
LOCK_FILE="${LOCK_FILE:-/tmp/huixing-breathe.lock}"

# 并发锁
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "[$(date)] 上次呼吸仍在运行 · 本次跳过"
    exit 0
fi

cd "$REPO_ROOT" || { echo "[$(date)] FATAL: $REPO_ROOT 不存在"; exit 1; }

command -v python3 >/dev/null || { echo "[$(date)] FATAL: python3 未安装"; exit 1; }
[ -x "$BREATHE_PY" ] || { echo "[$(date)] FATAL: breathe.py 不可执行"; exit 1; }

echo "[$(date)] === 主动呼吸开始 ==="

# 1. pull 最新
git pull --rebase --autostash -q 2>&1 | head -3 || echo "[$(date)] WARN: git pull 失败 · 继续"

# 2. 跑呼吸（输出路径在脚本内默认 学习参考/世界呼吸/<date>-draft.md）
if ! python3 "$BREATHE_PY"; then
    echo "[$(date)] ERROR: breathe.py 失败"
    exit 1
fi

# 3. 如有新草稿，commit + push
DRAFT_DIR="$REPO_ROOT/学习参考/世界呼吸"
if [ -n "$(git -C "$REPO_ROOT" status --porcelain "$DRAFT_DIR" 2>/dev/null)" ]; then
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" add "$DRAFT_DIR"
    git -c user.name="$GIT_USER_NAME" -c user.email="$GIT_USER_EMAIL" \
        commit -m "chore(auto): 呼吸草稿 $(date '+%Y-%m-%d')"
    if git push origin master 2>&1 | head -3; then
        echo "[$(date)] ✓ 呼吸完成 + 推送（草稿待达理审）"
    else
        echo "[$(date)] WARN: push 失败 · 本地 commit 已保存"
    fi
else
    echo "[$(date)] ✓ 呼吸完成 · 无新草稿"
fi
