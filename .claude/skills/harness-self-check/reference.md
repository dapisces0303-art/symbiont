# Harness 自巡检 · 详细机制

> SKILL.md 是必加载层，本文件是按需加载层（含算法细节 / 维护 / 误报处理）。

## 一、5 个扫描任务的算法

### 任务 1：死链检测（scan deadlinks）

**算法**：
1. `pathlib.Path.rglob('*.md')` 列出全仓 markdown
2. 排除：`.git/` / `tmp/` / `项目彗行/沉淀日志.md` / `本体协作框架/自省/反思日志.md`
3. 正则 `\[([^\]]+)\]\(([^)]+)\)` 提取所有 `[text](url)` 链接
4. 排除外链：`http://` / `https://` / `mailto:` / 仅锚点 `#xxx`
5. 路径解析：
   - `~/` 开头 → `os.path.expanduser`
   - 其他 → 相对于当前 .md 文件目录解析
   - 截掉 `#anchor` 部分（只校验文件存在，不校验 anchor）
6. `Path.exists()` 检查
7. 输出：`<file>:<line> — 链接失效 [text](url) → <resolved>`

**严重度**：🔴
**典型误报**：
- 链接到 anchor `#xxx` 但 file 存在 → 不报（算法不校验 anchor）
- 链接到 ipa 协议或自定义 scheme → 不报

### 任务 2：对外接口契约路径校验（scan contracts）

**目标**：[`本体协作框架/对外接口.md`](~/IdeaProjects/pisces/me/本体协作框架/对外接口.md) 表里所有路径都有效。

**算法**：
1. 读 `对外接口.md`
2. 提取 backtick 内路径：
   - `` `(xxx.md|xxx.sh|xxx.json|xxx.py)` `` 文件
   - `` `(xxx/)` `` 目录
3. 过滤明显不是路径的（含空格 / 等号 / 注释井号开头）
4. 路径解析（同任务 1）
5. 检查存在
6. 输出：`本体协作框架/对外接口.md — 契约路径失效 \`xxx\``

**严重度**：🔴（对外接口契约破损会影响所有消费者）

### 任务 3：用户级 @ 注入 + deploy.sh（scan injection）

**目标**：
- `~/.claude/CLAUDE.md` 里所有 `@~/...` 路径有效
- 分身 `分身彗行/服务器/deploy.sh` 里所有引用路径有效

**算法**：
1. 读 `~/.claude/CLAUDE.md`
2. 正则 `@(~?\S+)` 提取 @ 注入路径
3. 路径解析 + 存在检查
4. 读 `分身彗行/服务器/deploy.sh`
5. 正则 `(本体协作框架|彗行|达理|分身彗行|项目彗行)/[^\s\)\'"\$#]+` 提取仓内路径
6. 路径解析 + 存在检查

**严重度**：🔴（@ 路径失效 = 用户级 CLAUDE.md 注入失败 = 所有项目都受影响）

### 任务 4：废弃术语（scan concepts）

**目标**：废弃术语不应出现在**当前生效文档**里。

**算法**：
1. 维护废弃术语清单（见 `scan.py` 的 `DEPRECATED_TERMS`）
2. 遍历全仓 .md（排除沉淀日志/反思日志/tmp）
3. 逐行 grep 旧术语
4. 输出：`<file>:<line> — 废弃术语 'xxx' → 应改用 'yyy'（废弃于 zzz）`

**严重度**：🟠（不影响功能，但概念漂移）

**维护规则**：每次重构后必须更新 `DEPRECATED_TERMS` —— 重构 skill 阶段三 §「回写认知」要求。

### 任务 5：文件新鲜度（scan freshness）

**目标**：超过 90 天未修改的核心文件标为"待审视"。

**算法**：
1. 遍历核心目录的 .md（彗行/ 达理/ 本体协作框架/ 项目彗行/ 分身彗行/ 彗行的AI 团队/ 学习参考/）
2. `git log -1 --format=%ct <file>` 拿最后提交时间戳
3. 距今 > 90 天 → 报告
4. 排除：沉淀日志.md / 反思日志.md / 巡检日志.md（历史性文件）

**严重度**：🟢（hint · 不一定要改）

## 二、报告格式（all 子命令产出）

```markdown
### YYYY-MM-DD HH:MM · 自动巡检（防腐）

**扫描范围**：全仓 .md 文件（排除 tmp/ 沉淀日志.md 反思日志.md）
**结论**：🔴 N 项 / 🟠 N 项 / 🟢 N 项

#### 🔴 死链（N 项）
- `<file>:<line>` — 链接失效 [xxx](yyy) → /abs/yyy

#### 🔴 对外接口契约（N 项）
...

#### 🟠 废弃术语（N 项）
...

#### 🟢 文件新鲜度（N 项）
...

---
```

每段最多 50 项（多于此截断 + 提示）。

## 三、维护规则

### 添加新扫描任务

1. 在 `scan.py` 加一个 `scan_xxx(root)` 函数，返回 `[(file, line, msg), ...]`
2. 在 `SEVERITY` 字典加入严重度
3. 在 `cmd_all` 的 `scans` 字典加入
4. 在 `main()` 的 argparse choices 加入
5. 在 `本体协作框架/巡检/防腐.md` 加一段描述

### 更新废弃术语清单

每次重构后：
1. 编辑 `scan.py` 的 `DEPRECATED_TERMS`
2. 同步更新 `本体协作框架/巡检/防腐.md` 「废弃术语清单」表

### 误报处理

- 添加到 `EXCLUDED_DIRS` / `EXCLUDED_FILES`
- 或加排除规则到具体 scan 函数

### 环境要求

- Python 3.6+（pathlib / f-string）
- Git（用于新鲜度扫描）
- 跨 macOS / Linux 兼容（用 pathlib 而非 bash realpath）

## 四、为什么自己写不用 markdown-link-check / lychee

业界工具的限制：
- **markdown-link-check / lychee**：只做死链，不做契约校验 / 废弃术语 / @ 注入路径
- **Vale**：偏 prose style，不适合体系契约校验
- **Swimm**：商业产品 + 绑定其平台

我们需求是**体系特定**的（对外接口契约 / 用户级 @ 注入 / 废弃术语清单），单 Python 文件 ~300 行可全覆盖，可控性更高。

任务 1 死链可以将来如需更严谨可换成包装 `lychee` 调用，但当前实现已够。
