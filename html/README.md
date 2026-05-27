# 彗行体系展示页

> 体系所有讨论的「活体」可视化。**视觉用思维导图 + 渐进披露 + 多色彩动画**；**数据从源 md / git log 自动抽取**——体系演化 = 页面演化。

## 怎么打开

```bash
# 推荐：起本地 http server（避免 file:// 下 fetch CORS）
cd ~/IdeaProjects/pisces/me/html
python3 -m http.server 8765
# 浏览器打开 http://localhost:8765
```

或者直接 `open html/index.html`，但 `data.json` fetch 可能被 CORS 拦截（浏览器差异）。

## 页面清单

| 页面 | 内容 | 核心组件 |
|---|---|---|
| `index.html` | 体系全景 + 4 实体 + 8 支柱 + 入口 | 中心放射 mindmap + 四环节循环图 + KPI |
| `automation.html` | **彗行自动 vs 达理关注矩阵**（核心诉求） | 双 mindmap 对照 + 渐进时间轴 + 边界卡片 |
| `metabolism.html` | 6 路反哺 + 四环节代谢 + L1-L4 + 长程自主迭代 | 旋转循环图 + 径向 mindmap + L1-L4 阶梯 |
| `collaboration.html` | 协作约定 + 灵魂契约 4 条 | 灵魂卡 + 折叠展开规则列表 + 自检卡片 |
| `evolution.html` | 学习反哺 + 演进维度 + DGM Archive | 学习卡 + L1-L4 阶梯 + 正反 archive |
| `skills-agents.html` | skill · agent · 巡检 · 重构 | 径向 mindmap × 2 + 12 维彩色卡片 |
| `status.html` | QUALITY_SCORE + 最近巡检 + git commit + cron | 8 支柱评分网格 + commit 流 + cron 卡片 |

## 演进一致性机制

```
源 .md / SKILL.md frontmatter / git log / 巡检日志.md
       ↓
html/generate.py  ← Python 标准库 · 无依赖
       ↓ 抽取
html/data.json  ← 体系实时快照（22+ KB）
       ↓ fetch
html/*.html  ← 渲染时读 data.json
       ↓
浏览器  ← 永远跟源同步
```

### 何时跑 generate.py

- **手动**：每次仓内有重要 commit 后 `python3 html/generate.py`
- **自动**（推荐 · 待接入）：分身 cron · 每天 03:30 跑（跟 03:00 巡检同节奏）

接入分身 cron（追加到 `README.md` 的 crontab 段）：
```bash
30 3 * * * cd /root/me && python3 html/generate.py && git add html/data.json && git diff --cached --quiet || (git commit -m "chore: 每日数据快照刷新" && git push)
```

## 抽取的数据字段（data.json schema）

| 字段 | 来源 | 用途 |
|---|---|---|
| `entities` | 静态：4 实体 | 首页实体卡 |
| `pillars` | 静态：8 支柱 | 首页 + status |
| `metabolism_4steps` | 静态：四环节 | 首页 + metabolism |
| `feedback_loops` | 静态：6 路反哺 | metabolism mindmap |
| `l1_l4` | 静态：L1-L4 | 多页 |
| `protocols` | 抽自 `本体协作框架/自省/协作约定.md` | collaboration / index |
| `quality_score` | 抽自 `本体协作框架/QUALITY_SCORE.md` | status |
| `skills` | 扫 `.claude/skills/*/SKILL.md` frontmatter | skills-agents |
| `agents` | 扫 `.claude/agents/*.md` frontmatter | skills-agents |
| `recent_commits` | `git log --oneline -10` | status |
| `latest_inspection` | 抽自 `本体协作框架/巡检/巡检日志.md` 最新一条 | status |
| `learning_topics` | 扫 `学习参考/` 子目录 | evolution |
| `cron` | 抽自 `README.md` crontab 代码块 | status |
| `automation` | 静态：业务规则（彗行做 / 达理做 / rhythm） | automation |

> 大部分字段从源文件实时抽取。`automation` 暂为静态编码——未来如果达理在协作约定 / 演进.md 中显式登记分工矩阵，可改为从源 md 抽取。

## 视觉技术栈

- **纯静态 HTML5 + vanilla JS**（无构建依赖）
- **Google Fonts**：Source Serif 4（标题）+ Inter（正文）+ JetBrains Mono（代码）
- **10 色调色板**：coral · amber · lime · emerald · cyan · blue · indigo · violet · pink · rose
- **MindMap 组件**：自研 SVG + JS（`mindmap.js`）— 支持 tree-h / tree-v / radial / cycle 四种 layout · 渐进展开 · 节点动画 · 连线绘制
- **动画**：滚动渐入 · hero slide · hue-cycle · 卡片悬浮抬升 · 循环图旋转 · pulse 脉动 · 连线 stroke-dasharray 绘制

## 操作

| 键 | 作用 |
|---|---|
| 点击节点 | 展开/收起其子节点 |
| <kbd>空格</kbd> | mindmap 全展开 |
| <kbd>Esc</kbd> | mindmap 全收起 |

## 怎么继续演化

1. **数据层升级**：扩展 `generate.py` 抽取更多字段（如反思日志事件列表、被否决提案列表）
2. **视觉层升级**：可以在 [Claude Design](https://claude.ai) 里以本目录为起点做视觉升级，再 handoff 回 Claude Code 接入 data.json
3. **机制层升级**：把 `automation` 静态字段改为从源 md 抽取，让分工矩阵也跟随体系演化

## 文件依赖图

```
index.html  ─┐
automation.html ─┤
metabolism.html ─┤
collaboration.html ─┼─→ render.js（加载 data.json + 导航 + footer + 滚动渐入）
evolution.html ─┤    └─→ data.json（generate.py 产物）
skills-agents.html ─┤
status.html ─┘
             └─→ mindmap.js（思维导图组件 · 多页面共用）
             └─→ style.css（统一视觉风格 · 10 色调色板）
```
