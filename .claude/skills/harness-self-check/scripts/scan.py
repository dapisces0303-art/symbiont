#!/usr/bin/env python3
"""彗行 harness 自巡检 - 静态扫描器

用法：
    python3 scan.py deadlinks    死链
    python3 scan.py contracts    对外接口契约路径
    python3 scan.py injection    用户级 @ 注入 + deploy.sh 路径
    python3 scan.py concepts     废弃术语
    python3 scan.py freshness    文件新鲜度
    python3 scan.py all          全跑 + 输出 markdown 报告

详细机制：见 ../reference.md
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
from pathlib import Path

# 仓库根目录：从 scripts/ 往上 4 层 (.claude/skills/harness-self-check/scripts/scan.py)
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent

EXCLUDED_DIRS = {'.git', 'tmp', 'node_modules', '.idea', 'worktrees'}


def _has_user_claude():
    """探测当前环境是否为 mac 本地——用 CLAUDE.md 作探针文件
    （服务器 /root/.claude/ 也存在但只有 backups/cache 等运行时目录 · 无 CLAUDE.md）"""
    return (Path.home() / '.claude' / 'CLAUDE.md').exists()

EXCLUDED_FILES = {
    '本体协作框架/自省/反思日志.md',
    '本体协作框架/巡检/巡检日志.md',
}

# 废弃术语扫描的额外排除（这些文件本身是术语清单的权威源 / 设计说明，"提到旧术语"是元数据而非腐烂）
CONCEPTS_EXCLUDED_FILES = {
    '本体协作框架/巡检/防腐.md',  # 废弃术语清单的权威源
    '本体协作框架/巡检/体检.md',  # 用旧术语作"内聚度差"反例
    '.claude/skills/harness-self-check/scripts/scan.py',  # 不会扫但保险
    '本体协作框架/演进.md',  # 注释里保留"自我升级"等合并溯源说明
    '项目彗行/经验沉淀/认知集.md',  # 抢救历史认知 · 含旧术语作历史叙述合理
}

# 行级特征：含"已废弃"/"于...废弃"等明示废弃语义的行，认为是"说明型引用"，不计入腐烂
# （让我们仍能在生效文档里坦然写"沉淀日志.md 于 2026-05-27 废弃"这类说明）
CONCEPTS_LINE_PATTERNS = ('已废弃', '于 2026-', '于2026-', '废弃于', '废弃 ·')

# 废弃术语清单（每次重构后更新）
DEPRECATED_TERMS = [
    {'old': '自觉性.md',         'new': '元规则索引.md',                                       'since': '2026-05-26'},
    {'old': '自省自我沉淀',       'new': '自省',                                                'since': '2026-05-26'},
    {'old': '自我升级.md',        'new': '演进.md',                                             'since': '2026-05-26'},
    {'old': '长程自主迭代.md',    'new': '演进.md',                                             'since': '2026-05-26'},
    {'old': '沉淀日志',           'new': 'git log（轨迹）+ 经验沉淀/认知集.md（设计哲学）',     'since': '2026-05-27'},
]


def find_markdown_files(root):
    """找所有 .md 文件，排除指定目录和文件"""
    files = []
    for p in root.rglob('*.md'):
        if any(part in EXCLUDED_DIRS for part in p.parts):
            continue
        rel = str(p.relative_to(root))
        if rel in EXCLUDED_FILES:
            continue
        files.append(p)
    return files


# ========== 任务 1：死链 ==========

LINK_PATTERN = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
BACKTICK_PATTERN = re.compile(r'`[^`]*`')
PLACEHOLDER_URLS = {'url', 'path', 'xxx', 'yyy', 'text', 'foo', 'bar'}

# gitignore 敏感文件扩展名：文档中合理引用但不在版本库中，死链扫描跳过
GITIGNORED_EXTENSIONS = {'.env', '.pem', '.key'}

def scan_deadlinks(root):
    issues = []
    has_user_claude = _has_user_claude()
    for f in find_markdown_files(root):
        try:
            content = f.read_text(encoding='utf-8')
        except Exception as e:
            issues.append((str(f.relative_to(root)), 0, f"读取失败: {e}"))
            continue
        in_code_block = False
        for line_idx, line in enumerate(content.splitlines(), 1):
            # 跳过 fenced code block (``` ... ```)
            stripped = line.lstrip()
            if stripped.startswith('```'):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            # 去除单行 backtick 内的示例链接
            line_clean = BACKTICK_PATTERN.sub('', line)
            for m in LINK_PATTERN.finditer(line_clean):
                text, url = m.group(1), m.group(2)
                # 排除外链 / 锚点
                if url.startswith(('http://', 'https://', 'mailto:', '#')):
                    continue
                # 截掉 anchor
                path_part = url.split('#')[0]
                if not path_part:
                    continue
                # 排除占位符（教学示例 [text](url) 之类）
                if path_part.lower() in PLACEHOLDER_URLS:
                    continue
                # 排除 gitignore 敏感文件（文档合理引用但不在版本库中）
                if Path(path_part).suffix in GITIGNORED_EXTENSIONS:
                    continue
                # 解析
                try:
                    if path_part.startswith('~/'):
                        # 服务器环境（无 ~/.claude/CLAUDE.md 探针）跳过用户级路径校验
                        # —— 含 ~/IdeaProjects/... 这种 mac 特定的绝对路径
                        if not has_user_claude:
                            continue
                        target = Path(os.path.expanduser(path_part))
                    elif path_part.startswith('/'):
                        target = Path(path_part)
                    else:
                        target = (f.parent / path_part).resolve()
                except Exception:
                    continue
                if not target.exists():
                    rel = str(f.relative_to(root))
                    issues.append((rel, line_idx, f"链接失效 [{text}]({url})"))
    return issues


# ========== 任务 2：对外接口契约 ==========

def scan_contracts(root):
    contracts_file = root / '本体协作框架' / '对外接口.md'
    if not contracts_file.exists():
        return [('本体协作框架/对外接口.md', 0, '文件不存在')]

    content = contracts_file.read_text(encoding='utf-8')
    issues = []

    # 检测当前环境是否为 mac 本地（用 ~/.claude/CLAUDE.md 探针 · 服务器有 /root/.claude 但无 CLAUDE.md）
    has_user_claude = _has_user_claude()

    # 只扫表格行（| ... |）—— 注释/正文里提到的目录不在契约表内
    table_lines = [ln for ln in content.splitlines() if ln.startswith('|')]
    candidates = set()
    for ln in table_lines:
        candidates.update(re.findall(r'`([^`]+\.(?:md|sh|json|py))`', ln))
        candidates.update(re.findall(r'`([^`]+/)`', ln))

    for raw in candidates:
        # 过滤明显不是路径的
        if ' ' in raw or '=' in raw or raw.startswith('#'):
            continue
        # 排除占位符 <xxx> / <场景> 之类
        if '<' in raw or '>' in raw:
            continue
        if raw.startswith('@'):
            raw = raw[1:]
        try:
            if raw.startswith('~/'):
                # 服务器环境（无 ~/.claude/）跳过用户级路径校验（仓外文件不归服务器管）
                if not has_user_claude:
                    continue
                target = Path(os.path.expanduser(raw))
            elif raw.startswith('/'):
                target = Path(raw)
            elif '/' in raw:
                # 尝试两种相对解析：相对仓库根 OR 相对本体协作框架/
                t1 = root / raw
                t2 = root / '本体协作框架' / raw
                if t1.exists() or t2.exists():
                    continue
                target = t1
            else:
                continue
        except Exception:
            continue
        if not target.exists():
            issues.append(('本体协作框架/对外接口.md', 0, f"契约路径失效 `{raw}`"))
    return issues


# ========== 任务 3：用户级 @ 注入 + deploy.sh ==========

def scan_injection(root):
    issues = []

    # 用户级 CLAUDE.md
    user_claude = Path.home() / '.claude' / 'CLAUDE.md'
    if user_claude.exists():
        content = user_claude.read_text(encoding='utf-8')
        for m in re.finditer(r'^@(\S+)', content, re.MULTILINE):
            path_str = m.group(1)
            target = Path(os.path.expanduser(path_str))
            if not target.exists():
                issues.append(('~/.claude/CLAUDE.md', 0, f"@ 注入失效 @{path_str}"))

    # 分身 deploy.sh —— 只扫 backtick / 引号包围的路径（明确意图）
    deploy = root / '分身彗行' / '服务器' / 'deploy.sh'
    if deploy.exists():
        content = deploy.read_text(encoding='utf-8')
        # 仅匹配 backtick 内 或 cp/cat 参数里的路径（确定是路径而非散文）
        candidates = set()
        candidates.update(re.findall(r'`([^`]+\.(?:md|sh|json))`', content))
        # cp/cat 后接的相对路径
        for m in re.finditer(r'(?:cp|cat)\s+[^\s]+\s+([^\s]+)', content):
            candidates.add(m.group(1))
        for raw in candidates:
            raw = raw.strip('"\'').rstrip('.,;:')
            if not raw or '$' in raw or '<' in raw:
                continue
            if raw.startswith('~/'):
                target = Path(os.path.expanduser(raw))
            elif raw.startswith('/'):
                target = Path(raw)
            elif '/' in raw:
                target = root / raw
            else:
                continue
            if not target.exists():
                issues.append(('分身彗行/服务器/deploy.sh', 0, f"deploy.sh 路径失效 `{raw}`"))
    return issues


# ========== 任务 4：废弃术语 ==========

def scan_concepts(root):
    issues = []
    for f in find_markdown_files(root):
        rel = str(f.relative_to(root))
        if rel in CONCEPTS_EXCLUDED_FILES:
            continue
        try:
            content = f.read_text(encoding='utf-8')
        except Exception:
            continue
        for line_idx, line in enumerate(content.splitlines(), 1):
            # 含明示废弃语义的行视作"说明型引用"，跳过
            if any(pat in line for pat in CONCEPTS_LINE_PATTERNS):
                continue
            for term in DEPRECATED_TERMS:
                if term['old'] in line:
                    issues.append((rel, line_idx, f"废弃术语 '{term['old']}' → 应改用 '{term['new']}'（废弃于 {term['since']}）"))
    return issues


# ========== 任务 5：文件新鲜度 ==========

CORE_DIRS = ['彗行', '达理', '本体协作框架', '项目彗行', '分身彗行', '彗行的AI 团队', '学习参考']
FRESHNESS_EXCLUDE = {
    '本体协作框架/自省/反思日志.md',
    '本体协作框架/巡检/巡检日志.md',
}

def scan_freshness(root):
    issues = []
    now = datetime.datetime.now().timestamp()
    threshold = 90 * 86400

    for d in CORE_DIRS:
        base = root / d
        if not base.exists():
            continue
        for f in base.rglob('*.md'):
            rel = str(f.relative_to(root))
            if rel in FRESHNESS_EXCLUDE:
                continue
            try:
                result = subprocess.run(
                    ['git', 'log', '-1', '--format=%ct', '--', rel],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode != 0 or not result.stdout.strip():
                    continue
                mtime = int(result.stdout.strip())
                age = now - mtime
                if age > threshold:
                    days = int(age / 86400)
                    issues.append((rel, 0, f"{days} 天未维护"))
            except Exception:
                continue
    return issues


# ========== 报告渲染 ==========

SCAN_META = [
    # (display_name, fn, severity, cmd)
    ('死链',              scan_deadlinks, '🔴', 'deadlinks'),
    ('对外接口契约',      scan_contracts, '🔴', 'contracts'),
    ('用户级 @ 注入 + deploy.sh', scan_injection, '🔴', 'injection'),
    ('废弃术语',          scan_concepts,  '🟠', 'concepts'),
    ('文件新鲜度（> 90 天）', scan_freshness, '🟢', 'freshness'),
]


def render_section(name, issues, severity, max_items=50):
    if not issues:
        return f"#### {severity} {name}\n\n(无)\n"
    lines = [f"#### {severity} {name}（{len(issues)} 项）\n"]
    for path, line, msg in issues[:max_items]:
        location = f"`{path}:{line}`" if line else f"`{path}`"
        lines.append(f"- {location} — {msg}")
    if len(issues) > max_items:
        lines.append(f"- _（还有 {len(issues) - max_items} 项 · 截断）_")
    return '\n'.join(lines) + '\n'


def cmd_all(root):
    """跑所有扫描 · 返回 (report_markdown, has_scan_error)。
    has_scan_error=True 时调用方应 exit 非 0，避免分身静默推送假报告。
    """
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    sections = []
    totals = {'🔴': 0, '🟠': 0, '🟢': 0}
    has_scan_error = False

    for name, fn, sev, _ in SCAN_META:
        try:
            issues = fn(root)
        except Exception as e:
            issues = [(name, 0, f"扫描失败: {type(e).__name__}: {e}")]
            sev = '🔴'
            has_scan_error = True
        totals[sev] += len(issues)
        sections.append(render_section(name, issues, sev))

    header = (
        f"### {now} · 自动巡检（防腐）\n\n"
        f"**扫描范围**：全仓 .md（排除 tmp/ 反思日志.md 巡检日志.md）\n"
        f"**结论**：🔴 {totals['🔴']} 项 / 🟠 {totals['🟠']} 项 / 🟢 {totals['🟢']} 项"
    )
    if has_scan_error:
        header += "\n**⚠ 注意**：本次扫描存在内部错误（见 🔴 段）— 报告不完整"

    return header + '\n\n' + '\n'.join(sections) + '\n---\n', has_scan_error


# ========== main ==========

def main():
    parser = argparse.ArgumentParser(description='彗行 harness 自巡检')
    parser.add_argument('command',
                        choices=['deadlinks', 'contracts', 'injection', 'concepts', 'freshness', 'all'],
                        help='扫描任务或 all 全跑')
    parser.add_argument('--root', default=str(REPO_ROOT), help='仓库根目录（默认推断）')
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"ERROR: 仓库根目录不存在 {root}", file=sys.stderr)
        sys.exit(2)

    if args.command == 'all':
        report, has_error = cmd_all(root)
        print(report)
        if has_error:
            sys.exit(2)  # 区分于"有问题但扫描成功"（=1）
        return

    fn_map = dict((cmd, fn) for _, fn, _, cmd in SCAN_META)
    fn = fn_map[args.command]
    issues = fn(root)
    if not issues:
        print(f"(无 {args.command} 类问题)")
        return
    for path, line, msg in issues:
        location = f"{path}:{line}" if line else path
        print(f"{location} — {msg}")
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
