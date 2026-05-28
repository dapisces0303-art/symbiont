# Symbiont

> **Toggle a protocol. Watch your AI break.**
>
> A live simulator + visualization framework for **human–AI collaboration governance**.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Zero dependencies](https://img.shields.io/badge/deps-zero-brightgreen.svg)](#tech-stack)
[![中文](https://img.shields.io/badge/lang-中文-red.svg)](README.zh-CN.md)

🎬 **[Live demo →](http://39.98.60.193:8989/governance.html)** · Toggle the four protocols on the left, click *Next scenario*, watch the AI's response change in real time.

![Symbiont Governance Simulator](docs/img/governance-simulator.gif)

---

## What is this?

Most AI tools visualize **what the model does** — code graphs, token flows, model metrics.

Symbiont visualizes **the rules between you and the model**:

- 🛡 **Protocols** — first-class, toggleable, auditable
- 🧠 **Cognitive layers (L1→L4)** — from raw traces to crystallized skills
- 🚫 **Rejected proposals** — track what was decided *against*, not just what shipped
- 📊 **Living-data scaffolding** — stdlib helpers in `src/generator/` for pulling git log / markdown frontmatter / YAML into a unified `data.json`. The shipped demo uses static data — you wire up your own `generate.py` in your project.

If you build with Claude Code, Cursor, Aider, or any agent harness — Symbiont is the *governance layer* sitting above the harness, not inside it.

## The killer interaction

Open `demo/governance.html`. You'll see:

| Left panel | Right panel |
|---|---|
| 4 protocol toggles (Verify before write · Reflect on completion · Escalate uncertainty · Separate generator & evaluator) | A live AI agent simulation |

**Try this**:

1. Click *Next scenario* with all 4 protocols **on** → agent verifies, refuses to fabricate, escalates uncertainty, asks for independent review.
2. Switch **off** "Verify before write" → reset → run scenario 1 again → **agent fabricates a database connection string**, complete with a fake password.
3. Switch off "Escalate uncertainty" → run scenario 3 → **agent confidently gives a wrong effort estimate** for an auth migration.
4. Switch off "Separate generator & evaluator" → run scenario 4 → **agent reviews its own proposal and declares it "solid"**.

That's the whole pitch. *No copy required.*

> *Today this is an interactive **visualization** of governance protocols — toggling them shapes the demo agent's responses, not your real IDE. Harness integration is on the [Roadmap](#roadmap).*

## Quick start

The fastest way: **just open the [live demo](http://39.98.60.193:8989/governance.html)**.

To run locally (GitHub mirror coming soon — currently lives in a parent monorepo):

```bash
git clone https://gitee.com/dapisces/me.git
cd me/symbiont
python3 -m http.server 8989
open http://localhost:8989/demo/governance.html
```

Zero dependencies. Pure HTML5 + Vanilla JS + SVG. The Python part is stdlib-only (data generator).

## Architecture

```
Source files (.md · YAML · git log)
         │
         ▼
   generate.py        ← Python, stdlib only
         │
         ▼
     data.json        ← unified snapshot
         │  fetch
         ▼
   HTML pages         ← render.js + mindmap.js
```

Three observable surfaces:

| Page | What it shows |
|---|---|
| `demo/index.html` | Architecture overview — radial mind map of the whole framework |
| `demo/cognition.html` | The L1→L4 cognitive ladder + recent traces |
| `demo/governance.html` | **The simulator** + rejected proposals |

## What's inside `src/`

### `mindmap.js` — Mind Map Component

- 4 layouts: `radial` · `tree-h` · `tree-v` · `cycle`
- Progressive disclosure (click to expand/collapse)
- SVG-based, smooth animations
- Keyboard: `Space` expand all, `Esc` collapse

### `style.css` — Design System

- 10-color warm-neutral palette
- Cards · KPIs · timelines · ladders · cycle diagrams
- Rebrand by overriding CSS variables (`--brand-gradient`, `--accent`, …)
- Fully responsive

### `render.js` — Render Engine

- Loads `data.json`, fires `symbiont:ready` custom event
- Scroll reveal via `IntersectionObserver`
- `data-bind` attribute for declarative data injection
- Nav/footer configurable via `window.SYMBIONT_CONFIG`

### `generator/` — Data Generator Framework

- `core.py` — git log parsing, markdown frontmatter, directory scanning
- `schema.py` — `data.json` field definitions
- Bring your own `generate.py` using these building blocks

## Use it in your own project

1. Copy `src/` into your project.
2. Write a `generate.py` that produces `data.json` matching `src/generator/schema.py`.
3. Drop the demo HTML pages next to it, edit copy, override `window.SYMBIONT_CONFIG`.
4. Run `python3 -m http.server` and your governance dashboard is live.

See [docs/customization.md](docs/customization.md) for rebranding, custom generators, navigation config, and the MindMap data structure.

## Why "Symbiont"?

A symbiont is an organism in obligate symbiosis with another — neither side functions alone.

Today's "AI harness" (Claude Code, Cursor, Aider, …) treats the model as a *tool*. Symbiont treats the relationship as a *living system* with its own metabolism (sense → decide → act → reflect), cognition (L1 traces → L4 crystallized skills), and governance (protocols you can audit and toggle).

It's not anti-harness. It sits **above** the harness: the harness handles tool calls, Symbiont handles the rules of engagement.

## Tech stack

- **Frontend**: Vanilla HTML5 + CSS + JS (no build step, no bundler)
- **Visualization**: SVG + JS (MindMap component, ~11 KB)
- **Data pipeline**: Python 3.6+ (stdlib only)
- **Fonts**: Source Serif 4 · Inter · JetBrains Mono (Google Fonts)

## Roadmap

- [ ] **Real harness hooks** — Claude Code / Cursor / Aider hooks that consume `data.json` protocols (turn this from a visualization into instrumentation)
- [ ] More simulator scenarios (multi-protocol interactions)
- [ ] CLI: `symbiont init` to scaffold into an existing repo
- [ ] Editable protocols in-browser (export back to YAML)
- [ ] Per-trace replay (L1 traces → animation)

PRs welcome. (Issue tracking will move to the GitHub mirror once it goes live — until then, file under [gitee.com/dapisces/me](https://gitee.com/dapisces/me/issues).)

## License

MIT — see [LICENSE](LICENSE).

---

<p align="center">
  <sub>Built with the metabolism: sense → decide → act → reflect.</sub><br>
  <sub><a href="README.zh-CN.md">中文</a> · <a href="http://39.98.60.193:8989/governance.html">Live demo</a></sub>
</p>
