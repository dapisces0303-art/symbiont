"""Symbiont · Data generator core utilities

Generic extraction framework — zero business data.
Users write their own generate.py by calling these helpers + filling schema fields.
"""
import json
import re
import subprocess
from pathlib import Path


def run(cmd, cwd=None):
    try:
        return subprocess.check_output(cmd, shell=True, cwd=cwd, universal_newlines=True).strip()
    except subprocess.CalledProcessError:
        return ""


def read(filepath):
    p = Path(filepath)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def parse_frontmatter(text):
    m = re.search(r"^---\n(.*?)\n---", text, re.S | re.M)
    if not m:
        return {}
    fm = m.group(1)
    result = {}
    for line in fm.splitlines():
        m2 = re.match(r"(\w+):\s*(.+)", line)
        if m2:
            result[m2.group(1)] = m2.group(2).strip()
    return result


def scan_dir_frontmatter(directory, name_field="name", desc_field="description", extra_fields=None):
    items = []
    d = Path(directory)
    if not d.exists():
        return items
    for item in sorted(d.iterdir()):
        if item.is_dir():
            skill_file = item / "SKILL.md"
            if not skill_file.exists():
                continue
            text = skill_file.read_text(encoding="utf-8")
        elif item.is_file() and item.suffix == ".md":
            text = item.read_text(encoding="utf-8")
        else:
            continue
        fm = parse_frontmatter(text)
        entry = {
            "name": fm.get(name_field, item.stem if item.is_file() else item.name),
            "description": fm.get(desc_field, "")[:200],
        }
        if extra_fields:
            for f in extra_fields:
                if f in fm:
                    entry[f] = fm[f]
        items.append(entry)
    return items


def extract_git_log(count=10, cwd=None):
    log = run(f"git log --oneline -{count} --format='%h|%s|%cr'", cwd=cwd)
    commits = []
    for line in log.splitlines():
        parts = line.split("|", 2)
        if len(parts) == 3:
            commits.append({"hash": parts[0], "subject": parts[1], "rel": parts[2]})
    return commits


def extract_from_md(filepath, title_pattern, item_pattern):
    text = read(filepath)
    title_match = re.search(title_pattern, text) if title_pattern else None
    count = int(title_match.group(1)) if title_match and title_match.lastindex else 0
    items = []
    if item_pattern:
        for m in re.finditer(item_pattern, text, re.S):
            items.append({"match": m.groups()})
    return {"count": count, "items": items}


def extract_code_block(filepath, language=""):
    text = read(filepath)
    pattern = r"```" + re.escape(language) + r"\n(.*?)```"
    blocks = re.findall(pattern, text, re.S)
    return blocks


def write_json(data, output_path):
    out = Path(output_path)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {out} ({out.stat().st_size} bytes)")
