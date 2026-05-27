#!/usr/bin/env bash
# QUALITY_SCORE 评分入口 · thin wrapper · 实际逻辑在 compute-quality-score.py
# 设计：本体协作框架/巡检/体检.md
# 用法：
#   compute-quality-score.sh          markdown 评分表
#   compute-quality-score.sh --json   JSON（便于 Propose-Guard 前后 diff）
python3 "$(dirname "$0")/compute-quality-score.py" "$@"
