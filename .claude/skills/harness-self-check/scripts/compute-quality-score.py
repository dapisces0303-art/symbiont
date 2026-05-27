#!/usr/bin/env python3
"""QUALITY_SCORE 机械化评分器

设计：本体协作框架/巡检/体检.md
8 支柱 × 5 维评分（0-5 分）；3 维可机械化（完整/新鲜/反哺），2 维待 LLM 判定（agent 可读性 / 内聚度）。

用法：
    python3 compute-quality-score.py           输出 markdown 评分表（含机械化 3 维 · LLM 2 维标 ?）
    python3 compute-quality-score.py --json    输出 JSON 便于后续 diff
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

# 仓库根目录：从 scripts/ 往上 4 层
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent

PILLARS = [
    "彗行",
    "达理",
    "本体协作框架",
    "项目彗行",
    "彗行的AI 团队",
    "分身彗行",
    "学习参考",
    ".claude",
]


def run_git(args, cwd=REPO_ROOT):
    """跑 git 命令，返回 stdout 字符串"""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout.strip()
    except Exception as e:
        print(f"WARN: git {args} 失败: {e}", file=sys.stderr)
        return ""


def score_completeness(pillar_dir):
    """完整性：入口齐 + 内容量
    0：无入口（无 index.md / CLAUDE.md / SOUL.md / USER.md / README.md）
    3：有入口，但 < 3 文件（内核型支柱如彗行/）
    5：有入口且 ≥ 3 文件（含子目录展开）
    """
    pillar_path = REPO_ROOT / pillar_dir
    if not pillar_path.exists():
        return 0
    md_files = list(pillar_path.rglob("*.md"))
    # 各种合法的入口文件
    entry_files = {"index.md", "README.md", "CLAUDE.md", "SOUL.md", "USER.md", "团队.md"}
    has_entry = any((pillar_path / e).exists() for e in entry_files)
    if not has_entry:
        return 0
    n = len(md_files)
    if n < 3:
        return 3  # 有入口但精简（内核型支柱合理）
    return 5


def score_freshness(pillar_dir):
    """新鲜度：最近实质 commit 时间（排除 chore(auto): 巡检日志）
    < 90 天 = 5；90-180 = 3；> 180 = 0
    """
    pillar_path = REPO_ROOT / pillar_dir
    if not pillar_path.exists():
        return 0
    # 找最近一次非自动 commit
    log = run_git([
        "log",
        "-1",
        "--format=%ct",
        "--invert-grep",
        "--grep=^chore(auto):",
        "--",
        pillar_dir,
    ])
    if not log:
        return 0
    try:
        commit_time = int(log)
    except ValueError:
        return 0
    age_days = (datetime.datetime.now().timestamp() - commit_time) / 86400
    if age_days < 90:
        return 5
    if age_days < 180:
        return 3
    return 0


def score_feedback_activity(pillar_dir):
    """反哺活跃度：3 个月内该支柱被改动的文件数（排除自动 commit）
    ≥ 3 文件 = 5；1-2 = 3；0 = 0
    """
    pillar_path = REPO_ROOT / pillar_dir
    if not pillar_path.exists():
        return 0
    output = run_git([
        "log",
        "--since=3 months ago",
        "--name-only",
        "--pretty=format:",
        "--invert-grep",
        "--grep=^chore(auto):",
        "--",
        pillar_dir,
    ])
    files = {line for line in output.split("\n") if line.strip()}
    n = len(files)
    if n >= 3:
        return 5
    if n >= 1:
        return 3
    return 0


def compute_all():
    """对 8 支柱计算 3 维机械化指标"""
    rows = []
    for pillar in PILLARS:
        comp = score_completeness(pillar)
        fresh = score_freshness(pillar)
        feedback = score_feedback_activity(pillar)
        rows.append({
            "pillar": pillar,
            "completeness": comp,
            "freshness": fresh,
            "agent_readability": None,  # 待 LLM 判定
            "feedback_activity": feedback,
            "cohesion": None,  # 待 LLM 判定
            "mechanical_subtotal": comp + fresh + feedback,
        })
    return rows


def format_markdown(rows):
    """输出 markdown 评分表 · 体检.md § 评分输出格式"""
    date = datetime.date.today().isoformat()
    lines = [
        f"## {date}（机械化指标 · LLM 2 维待补）",
        "",
        "| 支柱 | 完整 | 新鲜 | agent可读 | 反哺 | 内聚 | 机械小计 | 注脚 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    total_mech = 0
    for r in rows:
        lines.append(
            f"| {r['pillar']}/ | {r['completeness']} | {r['freshness']} | ? | "
            f"{r['feedback_activity']} | ? | {r['mechanical_subtotal']}/15 | _（待 LLM 注脚）_ |"
        )
        total_mech += r["mechanical_subtotal"]
    n = len(rows)
    avg = total_mech / n if n else 0
    lines.append("")
    lines.append(f"**机械小计均值**：{avg:.1f}/15（满分 15 = 完整 5 + 新鲜 5 + 反哺 5）")
    lines.append("")
    lines.append("**待 LLM 补**：agent 可读性 + 内聚度 两维需达理本地跑 skill 智能判断")
    lines.append("")
    lines.append("**Guard 用法**：本次评分对比上次同月评分 · 总分降 → reviewer 决断是否回滚")
    return "\n".join(lines)


def append_to_quality_score(content):
    """幂等追加到 QUALITY_SCORE.md · 同月已有评分则跳过（避免 cron 重复）"""
    qs_path = REPO_ROOT / "本体协作框架" / "QUALITY_SCORE.md"
    if not qs_path.exists():
        print(f"WARN: {qs_path} 不存在，跳过 append", file=sys.stderr)
        return False
    text = qs_path.read_text(encoding="utf-8")
    today_month = datetime.date.today().strftime("%Y-%m")
    # 幂等：同月已有 "## YYYY-MM" 标题则跳过
    if f"## {today_month}" in text:
        print(f"INFO: QUALITY_SCORE.md 已有 {today_month} 评分，跳过 append", file=sys.stderr)
        return False
    qs_path.write_text(text.rstrip() + "\n\n" + content + "\n", encoding="utf-8")
    print(f"✓ 评分已 append 到 {qs_path}", file=sys.stderr)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true", help="输出 JSON 而非 markdown")
    parser.add_argument("--append", action="store_true", help="把 markdown 评分追加到 QUALITY_SCORE.md（同月幂等）")
    args = parser.parse_args()

    rows = compute_all()

    if args.json:
        print(json.dumps({
            "date": datetime.date.today().isoformat(),
            "pillars": rows,
        }, ensure_ascii=False, indent=2))
    else:
        md = format_markdown(rows)
        print(md)
        if args.append:
            append_to_quality_score(md)


if __name__ == "__main__":
    main()
