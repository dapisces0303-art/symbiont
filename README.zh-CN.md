# Symbiont · 中文

> **关掉一条协议，看你的 AI 开始翻车。**
>
> 一个面向「人–AI 协作治理」的实时模拟器 + 可视化框架。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零-brightgreen.svg)](#技术栈)
[![English](https://img.shields.io/badge/lang-English-blue.svg)](README.md)

🎬 **[在线 demo →](http://39.98.60.193:8989/governance.html)** · 把左边四条协议中的任意一条关掉，点一下 *Next scenario*，看 AI 的回答怎么变。

![Symbiont 治理模拟器](docs/img/governance-simulator.gif)

---

## 这是什么？

市面上 AI 工具几乎都在可视化「模型在做什么」——代码图谱、token 流、模型指标。

Symbiont 可视化的是 **你和模型之间的规则**：

- 🛡 **协议（Protocols）**——一等公民，可开关，可审计
- 🧠 **认知分层（L1→L4）**——从原始轨迹到沉淀技能
- 🚫 **被拒绝的提案**——记录"决定不做什么"，不只是"做了什么"
- 📊 **活数据脚手架**——`src/generator/` 里的 stdlib helpers，把 git log / markdown frontmatter / YAML 抽进统一的 `data.json`。Demo 自带的是静态数据，你在自己的项目里写 `generate.py` 串起来。

如果你在用 Claude Code、Cursor、Aider 或者任何 AI agent harness——Symbiont 是坐在 harness **上方**的治理层，而不是 harness 内部的一个插件。

## 杀手级交互

打开 `demo/governance.html`，你会看到：

| 左侧面板 | 右侧面板 |
|---|---|
| 4 个协议开关（写前必验 · 完成必反射 · 不确定升级 · 生成评估分离） | 实时的 AI 模拟对话 |

**试一下**：

1. 全部 4 条协议**开着**，连续点 *Next scenario* → 模型主动验证、拒绝编造、坦诚不确定、要求独立评审。
2. **关掉** "Verify before write" → Reset → 再跑场景 1 → **AI 当场编造数据库连接字符串**，连密码都给得一脸自信。
3. 关掉 "Escalate uncertainty" → 跑场景 3 → **AI 信誓旦旦给出错误的工时估算**（把一个复杂的鉴权重构压成"大概 2 周"）。
4. 关掉 "Separate generator & evaluator" → 跑场景 4 → **AI 给自己写的方案做评审，结论是「挺扎实」**。

整个项目的卖点就是这个——*不用解释，看一眼就懂*。

> *当前这是一个治理协议的**可视化模拟器**——开关协议改变的是 demo agent 的响应，不是你正在用的 IDE。真 harness 集成在 [Roadmap](#路线图) 里。*

## 快速开始

最快的方式：**直接打开 [在线 demo](http://39.98.60.193:8989/governance.html)**。

本地运行（GitHub 独立仓库即将上线，目前住在父仓库里）：

```bash
git clone https://gitee.com/dapisces/me.git
cd me/symbiont
python3 -m http.server 8989
open http://localhost:8989/demo/governance.html
```

零依赖。纯 HTML5 + 原生 JS + SVG。Python 部分只用 stdlib（数据生成器）。

## 架构

```
源文件（.md · YAML · git log）
         │
         ▼
   generate.py        ← Python，仅 stdlib
         │
         ▼
     data.json        ← 统一快照
         │  fetch
         ▼
   HTML 页面          ← render.js + mindmap.js
```

三个可观察面：

| 页面 | 展示内容 |
|---|---|
| `demo/index.html` | 架构总览——整个框架的 radial 思维导图 |
| `demo/cognition.html` | L1→L4 认知阶梯 + 最近轨迹 |
| `demo/governance.html` | **模拟器** + 被拒绝的提案 |

## `src/` 内容

### `mindmap.js` — 思维导图组件

- 4 种布局：`radial` · `tree-h` · `tree-v` · `cycle`
- 渐进披露（点击展开/收起）
- SVG 渲染，动画流畅
- 键盘：`Space` 展开全部，`Esc` 收起

### `style.css` — 设计系统

- 10 色暖中性调色板
- 卡片 · KPI · 时间线 · 阶梯 · 循环图
- 改 CSS 变量即可换主题（`--brand-gradient`、`--accent` 等）
- 全响应式

### `render.js` — 渲染引擎

- 加载 `data.json`，触发 `symbiont:ready` 自定义事件
- `IntersectionObserver` 实现滚动出场动画
- `data-bind` 属性声明式数据注入
- 导航/页脚通过 `window.SYMBIONT_CONFIG` 配置

### `generator/` — 数据生成器框架

- `core.py` — git log 解析、markdown frontmatter、目录扫描
- `schema.py` — `data.json` 字段定义
- 用这些积木自己写 `generate.py`

## 在你自己的项目里用

1. 把 `src/` 复制到你的项目里。
2. 写一个 `generate.py`，按 `src/generator/schema.py` 输出 `data.json`。
3. 复制 demo 页面，改文案，override `window.SYMBIONT_CONFIG`。
4. 跑 `python3 -m http.server`，治理 dashboard 就上线了。

详见 [docs/customization.md](docs/customization.md)（改主题、自定义生成器、配置导航、MindMap 数据结构）。

## 为什么叫 "Symbiont"？

Symbiont 是「共生体」——两个生物互为彼此生存的必要条件。

今天的 "AI harness"（Claude Code、Cursor、Aider……）把模型当成一个 **工具**。Symbiont 把这段关系视作一个**有机体**——有它自己的代谢（感知→决策→执行→反思）、认知（L1 轨迹 → L4 沉淀技能）、治理（协议可审计、可开关）。

它不是要替代 harness。它**坐在 harness 上方**：harness 处理工具调用，Symbiont 处理协作规则。

## 技术栈

- **前端**：原生 HTML5 + CSS + JS（无构建步骤、无打包）
- **可视化**：SVG + JS（MindMap 组件，约 11 KB）
- **数据管道**：Python 3.6+（仅 stdlib）
- **字体**：Source Serif 4 · Inter · JetBrains Mono（Google Fonts）

## 路线图

- [ ] **真 harness 集成** —— Claude Code / Cursor / Aider 的 hook 消费 `data.json` 里的协议（把当前的"可视化"升级为"插桩"）
- [ ] 模拟器加更多场景（多协议联动）
- [ ] CLI：`symbiont init` 在已有仓库里脚手架化
- [ ] 浏览器内可编辑协议（导回 YAML）
- [ ] 单条轨迹回放（L1 轨迹 → 动画）

欢迎 PR。（独立 GitHub mirror 上线前，Issue 走 [gitee.com/dapisces/me](https://gitee.com/dapisces/me/issues)。）

## License

MIT — 见 [LICENSE](LICENSE)。

---

<p align="center">
  <sub>用代谢思想构建：感知 → 决策 → 执行 → 反思。</sub><br>
  <sub><a href="README.md">English</a> · <a href="http://39.98.60.193:8989/governance.html">在线 demo</a></sub>
</p>
