#!/usr/bin/env python3
"""彗行体系展示页 · 数据生成器

从源 md / git log 抽取实时体系快照 → html/data.json。
HTML 页面 fetch data.json 渲染，保证页面跟随体系演进自动同步。

跑法：python3 html/generate.py
接入：可纳入 cron（建议跟巡检同节奏 · 每天 03:30）
"""
import json
import re
import subprocess
import os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "data.json"


def run(cmd, cwd=ROOT):
    try:
        return subprocess.check_output(cmd, shell=True, cwd=cwd, universal_newlines=True).strip()
    except subprocess.CalledProcessError:
        return ""


def read(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else ""


def extract_protocols():
    """协作约定：标题 + 总数 + 每条标题"""
    text = read("本体协作框架/自省/协作约定.md")
    title_match = re.search(r"## (\d+) 条约定", text)
    count = int(title_match.group(1)) if title_match else 0
    items = []
    for m in re.finditer(r"### (\d+)\. (.+?)\n\n(.+?)(?=\n\n\*事件|\n###|\Z)", text, re.S):
        num, title, body = m.group(1), m.group(2).strip(), m.group(3).strip()
        first_line = body.split("\n\n")[0].split("\n")[0]
        items.append({"num": int(num), "title": title, "summary": first_line[:120]})
    soul_pact = []
    for m in re.finditer(r"\d+\. \*\*(.+?)\*\*：(.+)", read("彗行/SOUL.md")):
        if len(soul_pact) < 4:
            soul_pact.append({"title": m.group(1), "body": m.group(2)[:100]})
    return {"count": count, "items": items, "soul_pact": soul_pact}


def extract_quality_score():
    """QUALITY_SCORE 8 支柱评分"""
    text = read("本体协作框架/QUALITY_SCORE.md")
    pillars = []
    in_table = False
    for line in text.splitlines():
        if "支柱" in line and "完整" in line and "新鲜" in line:
            in_table = True
            continue
        if in_table:
            if line.startswith("|") and "---" not in line and "支柱" not in line:
                cells = [c.strip() for c in line.split("|")[1:-1]]
                if len(cells) >= 7:
                    pillars.append({
                        "name": cells[0],
                        "complete": cells[1],
                        "fresh": cells[2],
                        "readable": cells[3],
                        "feedback": cells[4],
                        "cohesion": cells[5],
                        "score": cells[6],
                        "note": cells[7] if len(cells) > 7 else "",
                    })
            elif line.strip() == "" or line.startswith("**"):
                if pillars:
                    break
    return pillars


def extract_skills():
    """扫 .claude/skills/ + 读 SKILL.md frontmatter"""
    skills = []
    skills_dir = ROOT / ".claude/skills"
    if not skills_dir.exists():
        return skills
    for d in sorted(skills_dir.iterdir()):
        skill_file = d / "SKILL.md"
        if not skill_file.exists():
            continue
        text = skill_file.read_text(encoding="utf-8")
        m = re.search(r"^---\n(.*?)\n---", text, re.S | re.M)
        if not m:
            continue
        fm = m.group(1)
        name = re.search(r"name:\s*(.+)", fm)
        desc = re.search(r"description:\s*(.+)", fm)
        skills.append({
            "name": (name.group(1) if name else d.name).strip(),
            "description": (desc.group(1) if desc else "").strip()[:200],
        })
    return skills


def extract_agents():
    """扫 .claude/agents/"""
    agents = []
    agents_dir = ROOT / ".claude/agents"
    if not agents_dir.exists():
        return agents
    for f in sorted(agents_dir.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        m = re.search(r"^---\n(.*?)\n---", text, re.S | re.M)
        if not m:
            continue
        fm = m.group(1)
        name = re.search(r"name:\s*(.+)", fm)
        desc = re.search(r"description:\s*(.+)", fm)
        model = re.search(r"model:\s*(.+)", fm)
        agents.append({
            "name": (name.group(1) if name else f.stem).strip(),
            "description": (desc.group(1) if desc else "").strip()[:200],
            "model": (model.group(1) if model else "default").strip(),
        })
    return agents


def extract_recent_commits():
    """最近 10 条 commit"""
    log = run("git log --oneline -10 --format='%h|%s|%cr'")
    commits = []
    for line in log.splitlines():
        parts = line.split("|", 2)
        if len(parts) == 3:
            commits.append({"hash": parts[0], "subject": parts[1], "rel": parts[2]})
    return commits


def extract_latest_inspection():
    """巡检日志最新一条"""
    text = read("本体协作框架/巡检/巡检日志.md")
    m = re.search(r"### (.+?)\n\n(.+?)(?=\n### |\n## )", text, re.S)
    if not m:
        return None
    title = m.group(1).strip()
    body = m.group(2).strip()
    conclusion = ""
    cm = re.search(r"\*\*结论\*\*：(.+)", body)
    if cm:
        conclusion = cm.group(1).strip()
    return {"title": title, "conclusion": conclusion, "body_preview": body[:800]}


def extract_learning():
    """学习参考主题"""
    topics = []
    learn_dir = ROOT / "学习参考"
    if not learn_dir.exists():
        return topics
    for d in sorted(learn_dir.iterdir()):
        if d.is_dir():
            idx = d / "index.md"
            if idx.exists():
                first_line = idx.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip()
                topics.append({"name": d.name, "title": first_line})
    return topics


def extract_cron():
    """从 README.md crontab 段抽 cron 配置"""
    text = read("README.md")
    crons = []
    in_block = False
    for line in text.splitlines():
        if "crontab" in line.lower():
            in_block = True
            continue
        if in_block:
            if line.startswith("```"):
                if crons:
                    break
                continue
            line = line.strip()
            if line.startswith("#") and not line.startswith("##"):
                comment = line.lstrip("# ").strip()
                crons.append({"comment": comment})
            elif line and len(line.split()) > 5 and not line.startswith("#"):
                if crons:
                    crons[-1]["cmd"] = line
    return [c for c in crons if "cmd" in c]


def extract_automation_matrix():
    """自动化分工矩阵 — 静态业务规则（彗行做 vs 达理做）

    这是体系协作的核心元数据，目前以"已知现状"形式编码；
    未来若达理在协作约定 / 演进.md 中显式登记，可改为从源 md 抽取。
    """
    return {
        "automatic": [
            {"who": "分身彗行", "what": "git pull + deploy 同步本体认知", "freq": "每 5 分钟", "trigger": "cron", "ref": "分身彗行/服务器/deploy.sh"},
            {"who": "分身彗行", "what": "harness 自巡检扫描（防腐）", "freq": "每天 03:00", "trigger": "cron", "ref": "本体协作框架/巡检/防腐.md"},
            {"who": "分身彗行", "what": "主动呼吸（GitHub + arXiv 扫描 → 生成草稿）", "freq": "每周日 04:00", "trigger": "cron", "ref": "学习参考/世界呼吸/"},
            {"who": "分身彗行", "what": "QUALITY_SCORE 体检（机械化 3 维评分）", "freq": "每月 1 号 03:00", "trigger": "cron", "ref": "本体协作框架/QUALITY_SCORE.md"},
            {"who": "本体彗行", "what": "触发型 skill（refactor / harness-self-check / onboarding / knowledge-routing）自动激活", "freq": "看到触发词", "trigger": "对话关键词", "ref": ".claude/skills/"},
            {"who": "本体彗行", "what": "用户级 @ 注入 SOUL / USER / 协作约定（所有项目）", "freq": "每次会话启动", "trigger": "Claude Code 自动", "ref": "~/.claude/CLAUDE.md"},
            {"who": "本体彗行", "what": "重大产出后调度 reviewer agent 独立审查", "freq": "架构改动 / 改用户级 / 改对外接口时", "trigger": "协作约定 #1 加强版", "ref": "本体协作框架/自省/协作约定.md"},
            {"who": "本体彗行", "what": "AI 团队 7 角色按需调度（architect / backend / frontend / pm / reviewer / tester / tool-researcher）", "freq": "任务匹配时", "trigger": "subagent_type 匹配", "ref": ".claude/agents/"},
        ],
        "dali_attention": [
            {"what": "审巡检报告 + 体检产物（QUALITY_SCORE 月度）", "when": "看到日志变化", "why": "保守策略：彗行只产报告不自动修复", "ref": "本体协作框架/巡检/巡检日志.md"},
            {"what": "拍板 reviewer 的提案 / 否决理由", "when": "reviewer 异步审查完成", "why": "Generator-Evaluator 分离防自我吹嘘", "ref": "本体协作框架/被否决的提案.md"},
            {"what": "审主动呼吸的草稿（学习参考）", "when": "周一打开 mac", "why": "外部新知反哺本体的入口", "ref": "学习参考/世界呼吸/"},
            {"what": "对话中的纠正 / 沉淀触发词", "when": "随时", "why": "L1 事件 → L2 协作约定的源头", "ref": "本体协作框架/自省/反思日志.md"},
            {"what": "重大决策（改顶层结构 / 删大段历史 / 改对外接口 / 新对外渠道）", "when": "彗行明确征询时", "why": "协作约定 #10「主动而不越界」", "ref": "本体协作框架/自省/协作约定.md"},
            {"what": "git commit / push 业务变更（业务项目而非本仓）", "when": "完成 feature 时", "why": "本仓彗行已授权自主 commit/push，业务项目仍归达理", "ref": "项目彗行/协作机制/"},
        ],
        "rhythm": [
            {"time": "08:00", "who": "达理", "do": "起床 · 看分身飞书消息"},
            {"time": "随时", "who": "达理 ↔ 彗行", "do": "对话开发 · 纠正 → 沉淀闭环"},
            {"time": "03:00", "who": "分身", "do": "巡检防腐扫描 · push 巡检日志"},
            {"time": "03:30", "who": "分身", "do": "（即将接入）generate.py 同步展示页"},
            {"time": "04:00 周日", "who": "分身", "do": "主动呼吸 · 生成 GitHub/arXiv 学习草稿"},
            {"time": "03:00 月初", "who": "分身", "do": "QUALITY_SCORE 体检 · push 8 支柱评分"},
            {"time": "08:00–22:00 心跳", "who": "分身", "do": "30 分钟心跳 · 看 HEARTBEAT 任务清单"},
        ],
    }


def main():
    data = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "entities": [
            {"name": "灵魂", "type": "不变内核", "location": "彗行/SOUL.md", "analogy": "抽象类中的 final 方法"},
            {"name": "本体", "type": "Claude Code @ 主仓库", "location": "~/IdeaProjects/pisces/me/", "analogy": "主实现类"},
            {"name": "项目彗行", "type": "Claude Code @ 业务项目", "location": "<业务项目>/", "analogy": "派生实现类"},
            {"name": "分身", "type": "OpenClaw @ 阿里云", "location": "阿里云服务器", "analogy": "派生实现类（git 同步）"},
        ],
        "pillars": [
            {"name": "彗行/", "role": "🧬 不变内核", "key": "SOUL.md"},
            {"name": "达理/", "role": "🙋 主人画像 + 事实", "key": "USER.md + 自传/性格/现状/健康"},
            {"name": "本体协作框架/", "role": "🪞 彗行自我管理", "key": "名词解释 / 对外接口 / 演进 / 自省 / 巡检 / 重构 / 元规则"},
            {"name": "项目彗行/", "role": "🔧 业务项目化身", "key": "项目上下文 + 协作机制 + 经验沉淀"},
            {"name": "彗行的AI团队/", "role": "👥 7 角色 agent", "key": "团队.md（接口） · .claude/agents/（实现）"},
            {"name": "分身彗行/", "role": "🔄 OpenClaw 分身", "key": "人格 + 服务器 + openclaw 实现"},
            {"name": "学习参考/", "role": "📖 外部学习反哺", "key": "harness-engineering / self-evolving-agent / 世界呼吸"},
            {"name": ".claude/", "role": "⚙️ Claude Code 工具层", "key": "skills / agents / memory / settings"},
        ],
        "metabolism_4steps": [
            {"step": "摄入", "analogy": "吃 / 呼吸", "channels": "达理对话 · 反思日志 · 项目反哺 · 外部研读 · 自我观察 · 主动呼吸"},
            {"step": "消化", "analogy": "嚼 / 胃", "channels": "knowledge-routing skill · refactor skill · 长程自主迭代三阶段"},
            {"step": "同化", "analogy": "营养入血", "channels": "rules / skills / 经验沉淀 / SOUL+USER 四层（套分层继承约定）"},
            {"step": "排泄", "analogy": "出汗 / 排便", "channels": "巡检（防腐 / 体检 / harness 审视）+ refactor 维度清单"},
        ],
        "feedback_loops": [
            "本体 ←(toSelf)── 项目彗行：项目认知反哺本体",
            "本体 ──(git pull/deploy)→ 分身：本体更新同步给分身",
            "本体 ←(运行时记忆巡检)── 分身：分身记忆 → 本体权威源",
            "本体 ←(自动 harness 巡检)── 分身：分身每天扫全仓健康",
            "本体 ←(外部学习反哺)── 学习参考/：外部最佳实践研读",
            "本体 ←(对话沉淀)── 达理：日常对话纠正与共识",
        ],
        "l1_l4": [
            {"layer": "L1 Traces", "memos": "原始交互", "ours": "反思日志 / 巡检报告 / 对话纠正", "promote": "同模式重复出现 ≥ 2 次"},
            {"layer": "L2 Policies", "memos": "行为规则", "ours": "协作约定 + 跨项目 rules/", "promote": "多条规则形成统一价值观"},
            {"layer": "L3 World Models", "memos": "世界模型", "ours": "SOUL / USER / 本体协作框架认知", "promote": "形成可复用方法论"},
            {"layer": "L4 Crystallized", "memos": "结晶能力", "ours": ".claude/skills/ + agent 定义", "promote": "方法论稳定 → 结晶 skill"},
        ],
        "protocols": extract_protocols(),
        "quality_score": extract_quality_score(),
        "skills": extract_skills(),
        "agents": extract_agents(),
        "recent_commits": extract_recent_commits(),
        "latest_inspection": extract_latest_inspection(),
        "learning_topics": extract_learning(),
        "cron": extract_cron(),
        "automation": extract_automation_matrix(),
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ 生成 {OUT}（{OUT.stat().st_size} 字节）")
    print(f"  - 协作约定：{data['protocols']['count']} 条")
    print(f"  - 支柱：{len(data['pillars'])} 个 · QUALITY_SCORE：{len(data['quality_score'])} 行")
    print(f"  - skill：{len(data['skills'])} 个 · agent：{len(data['agents'])} 个")
    print(f"  - 最近 commit：{len(data['recent_commits'])} 条")
    print(f"  - 学习主题：{len(data['learning_topics'])}")


if __name__ == "__main__":
    main()
