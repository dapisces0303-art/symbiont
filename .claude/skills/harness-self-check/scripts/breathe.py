#!/usr/bin/env python3
"""彗行主动呼吸 — 扫 GitHub Search + arXiv 找代谢相关项目/论文

设计：本体协作框架/演进.md § 2.1 摄入环节
触发：分身 cron 周一次（建议周日 04:00）或本地手动 `breathe.sh`
输出：学习参考/世界呼吸/<date>-draft.md（达理审完后去 -draft 后缀转正）

保守原则：脚本只生成草稿 · 不评估"是否值得吸收" · 由达理决断（协作约定 #1 加强版）
依赖：仅 stdlib（urllib + json）· 不需要 GitHub token（公开 API 60/小时足够）

用法：
    python3 breathe.py                       默认全主题扫
    python3 breathe.py --output /tmp/x.md    指定输出文件
    python3 breathe.py --since 2026-01-01    只看此日期后的项目/论文
"""
import argparse
import datetime
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# arXiv 要求请求间隔 ≥ 3 秒（rate limit）· GitHub 60/小时无 token
ARXIV_SLEEP_SEC = 3.5

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent

# 关键词清单从认知层读取（学习参考/index.md § 当前扫描关键词）
# 锚点：<!-- BREATHE_KEYWORDS_BEGIN --> ... <!-- BREATHE_KEYWORDS_END -->
KEYWORDS_SOURCE = REPO_ROOT / "学习参考" / "index.md"
KEYWORDS_FALLBACK = [
    "self-evolving agent",
    "agent memory",
    "agent harness",
]


def load_keywords():
    """从认知层 markdown 解析关键词清单（接口/实现分离 · 真权威源在认知层）"""
    if not KEYWORDS_SOURCE.exists():
        print(f"WARN: {KEYWORDS_SOURCE} 不存在，用 fallback", file=sys.stderr)
        return KEYWORDS_FALLBACK
    text = KEYWORDS_SOURCE.read_text(encoding="utf-8")
    begin = "<!-- BREATHE_KEYWORDS_BEGIN -->"
    end = "<!-- BREATHE_KEYWORDS_END -->"
    s = text.find(begin)
    e = text.find(end)
    if s < 0 or e < 0 or s >= e:
        print(f"WARN: {KEYWORDS_SOURCE} 找不到锚点，用 fallback", file=sys.stderr)
        return KEYWORDS_FALLBACK
    chunk = text[s + len(begin):e]
    kws = [line.strip()[2:].strip() for line in chunk.splitlines() if line.strip().startswith("- ")]
    return kws or KEYWORDS_FALLBACK

GITHUB_API = "https://api.github.com/search/repositories"
ARXIV_API = "http://export.arxiv.org/api/query"

USER_AGENT = "Huixing-Breathe/1.0 (huixing active breathing script)"


def http_get_json(url):
    """带 UA 的 GET · 返回 dict 或 None"""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"WARN: GET {url[:80]}... 失败: {e}", file=sys.stderr)
        return None


def http_get_text(url):
    """GET 文本（arXiv 返回 XML）"""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        print(f"WARN: GET {url[:80]}... 失败: {e}", file=sys.stderr)
        return ""


def search_github(keyword, since_date):
    """GitHub Search · 关键词 + stars > 200 + 最近活跃"""
    q = f"{keyword} stars:>200 pushed:>{since_date}"
    url = f"{GITHUB_API}?q={urllib.parse.quote(q)}&sort=stars&order=desc&per_page=5"
    data = http_get_json(url)
    if not data:
        return []
    return [
        {
            "name": item.get("full_name", ""),
            "url": item.get("html_url", ""),
            "stars": item.get("stargazers_count", 0),
            "desc": (item.get("description") or "")[:200],
            "updated": item.get("updated_at", "")[:10],
        }
        for item in (data.get("items") or [])[:5]
    ]


ATOM_NS = "{http://www.w3.org/2005/Atom}"


def search_arxiv(keyword, max_results=5):
    """arXiv 关键词搜索 · 按提交日期降序 · 含 rate limit sleep · ElementTree 解析"""
    time.sleep(ARXIV_SLEEP_SEC)  # 防 429
    q = urllib.parse.quote(f"all:{keyword}")
    url = f"{ARXIV_API}?search_query={q}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"
    xml = http_get_text(url)
    if not xml:
        return []
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as e:
        print(f"WARN: arXiv XML 解析失败 ({keyword}): {e}", file=sys.stderr)
        return []
    entries = []
    for entry in root.findall(f"{ATOM_NS}entry"):
        title_el = entry.find(f"{ATOM_NS}title")
        link_el = entry.find(f"{ATOM_NS}id")
        pub_el = entry.find(f"{ATOM_NS}published")
        sum_el = entry.find(f"{ATOM_NS}summary")
        title = (title_el.text or "").strip().replace("\n", " ") if title_el is not None else ""
        if not title:
            continue
        entries.append({
            "title": title,
            "url": (link_el.text or "").strip() if link_el is not None else "",
            "published": ((pub_el.text or "")[:10]) if pub_el is not None else "",
            "summary": ((sum_el.text or "").strip().replace("\n", " ")[:200]) if sum_el is not None else "",
        })
    return entries


def generate_draft(since_date):
    """生成呼吸日志草稿 markdown"""
    date = datetime.date.today().isoformat()
    keywords = load_keywords()
    lines = [
        f"# 世界呼吸日志 · {date} （脚本草稿 · 待达理审）",
        "",
        f"> 由 `breathe.py` 自动生成 · 关键词扫 GitHub Search + arXiv · 仅作摄入候选，**不代表已采纳**。",
        f"> 达理审完后：① 去 `-draft` 后缀转正 ② 按模板补「反哺动作」+「排泄信号」两段。",
        "",
        f"## 扫描参数",
        "",
        f"| 项 | 值 |",
        f"|---|---|",
        f"| 时间窗 | since {since_date} |",
        f"| 关键词（来源：学习参考/index.md） | {' / '.join(keywords)} |",
        f"| 源 | GitHub Search API (stars>200) + arXiv Latest |",
        "",
    ]

    for kw in keywords:
        lines.append(f"## 关键词：{kw}")
        lines.append("")

        gh = search_github(kw, since_date)
        if gh:
            lines.append("### GitHub")
            lines.append("")
            for r in gh:
                lines.append(f"- **[{r['name']}]({r['url']})** · ⭐ {r['stars']} · upd {r['updated']}")
                if r["desc"]:
                    lines.append(f"  > {r['desc']}")
            lines.append("")
        else:
            lines.append("### GitHub")
            lines.append("（无结果 / API 失败）")
            lines.append("")

        ax = search_arxiv(kw, max_results=3)
        if ax:
            lines.append("### arXiv")
            lines.append("")
            for r in ax:
                lines.append(f"- **[{r['title']}]({r['url']})** · pub {r['published']}")
                if r["summary"]:
                    lines.append(f"  > {r['summary']}")
            lines.append("")
        else:
            lines.append("### arXiv")
            lines.append("（无结果 / API 失败）")
            lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## 待达理补充（模板纪律 · 见 学习参考/世界呼吸/2026-05-27.md 首份样板）")
    lines.append("")
    lines.append("### 结果摘要（按高直接借鉴 / 中等 / 仅观察 / 不学 分级）")
    lines.append("")
    lines.append("_（待达理评判每个项目对彗行的相关度 + 是否立专题精读）_")
    lines.append("")
    lines.append("### 反哺动作")
    lines.append("")
    lines.append("_（待落地：升级 skill / 改 SOUL / 加协作约定 / 立新主题）_")
    lines.append("")
    lines.append("### 排泄信号")
    lines.append("")
    lines.append("_（本次扫描发现的可代谢老旧——纪律：呼吸 ≠ 堆资料，每次必须有反哺 + 排泄）_")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    default_output = REPO_ROOT / "学习参考" / "世界呼吸" / f"{datetime.date.today().isoformat()}-draft.md"
    parser.add_argument("--output", default=str(default_output), help=f"输出文件（默认 {default_output}）")
    default_since = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    parser.add_argument("--since", default=default_since, help=f"GitHub pushed:> 日期（默认 7 天前 = {default_since} · cron 周一次匹配；手动跑可指定更早）")
    args = parser.parse_args()

    draft = generate_draft(args.since)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(draft, encoding="utf-8")
    print(f"✓ 呼吸草稿已生成: {output_path}")
    print(f"  达理审完后：去 -draft 后缀 + 补反哺动作 + 排泄信号")


if __name__ == "__main__":
    main()
