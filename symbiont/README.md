# Symbiont

> Human-AI Symbiosis Visualization Framework

Visualize collaboration rules, cognitive layers, and living knowledge systems — with mind maps, progressive disclosure, and data that evolves with your project.

**Zero dependencies** · Pure HTML5 + Vanilla JS + SVG + Python

## Why Symbiont?

Most AI visualization tools focus on technical capabilities (code graphs, model metrics). Symbiont focuses on the **collaboration layer** — the rules, protocols, and cognitive structures that govern how humans and AI agents work together.

- **Protocols as first-class citizens** — Make collaboration rules visible, auditable, and adjustable
- **Cognitive layering (L1-L4)** — From raw traces to crystallized skills
- **Rejected proposals** — Track decisions, not just successes
- **Living data** — Source files → generator → data.json → pages. System evolves, visualization evolves.

## Quick Start

```bash
# Serve the demo (from project root)
cd symbiont
python3 -m http.server 8989
# Open http://localhost:8989/demo/
```

## Architecture

```
Source files (.md / YAML / git)
       ↓
generate.py  (Python · stdlib only)
       ↓
data.json  (unified snapshot)
       ↓ fetch
HTML pages  (render.js + mindmap.js)
```

## What's Inside

### `src/mindmap.js` — Mind Map Component

- 4 layouts: `radial` · `tree-h` · `tree-v` · `cycle`
- Progressive disclosure (click to expand/collapse)
- SVG-based with smooth animations
- Keyboard controls: `Space` expand all, `Esc` collapse

### `src/style.css` — Design System

- 10-color palette with warm neutrals
- Cards, KPIs, timelines, ladders, cycle diagrams
- Rebrand via CSS variable overrides (`--brand-gradient`, `--accent`, etc.)
- Fully responsive

### `src/render.js` — Render Engine

- `data.json` loader with custom event (`symbiont:ready`)
- Scroll reveal via IntersectionObserver
- `data-bind` attribute for declarative data injection
- Configurable nav/footer via `window.SYMBIONT_CONFIG`

### `src/generator/` — Data Generator Framework

- `core.py` — Generic extraction: git log, frontmatter, markdown, directory scanning
- `schema.py` — data.json field definitions
- Write your own `generate.py` using these building blocks

## Customization

See [docs/customization.md](docs/customization.md) for:
- Rebranding (CSS variables)
- Building your own `generate.py`
- Configuring navigation and footer
- MindMap data structure and API

## Demo Pages

| Page | Shows |
|------|-------|
| `demo/index.html` | Architecture overview with radial mind map |
| `demo/mindmap-demo.html` | All 4 layouts side by side |
| `demo/dashboard.html` | KPI cards, quality grid, timeline, cron schedule |

## Tech Stack

- **Frontend**: Vanilla HTML5 + CSS + JS (no build step)
- **Visualization**: SVG + JS (MindMap component)
- **Data pipeline**: Python 3.6+ (stdlib only)
- **Fonts**: Google Fonts (Source Serif 4, Inter, JetBrains Mono)

## License

MIT
