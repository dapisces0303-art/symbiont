# Customization Guide

## Rebranding

Override CSS variables in your page's `<style>`:

```css
:root {
  --brand-gradient: linear-gradient(135deg, #6366F1, #8B5CF6);
  --brand-pulse: linear-gradient(135deg, #6366F1, #8B5CF6);
  --bg-glow-1: rgba(99, 102, 241, 0.10);
  --bg-glow-2: rgba(139, 92, 246, 0.10);
  --bg-glow-3: rgba(16, 185, 129, 0.08);
  --accent: var(--c-indigo);
}
```

## Your Own Data

1. Copy `src/generator/core.py` into your project (or add `src/` to your `PYTHONPATH`)
2. Create a `generate.py` that imports its helpers (`run`, `read`, `parse_frontmatter`, …)
3. Point it at your source files (markdown, YAML frontmatter, git log)
4. Output `data.json` matching the field shape in `src/generator/schema.py` (mirrors `demo/data.json`)
5. HTML pages automatically load it via `render.js`

> The shipped `demo/generate_demo.py` only refreshes the timestamp — the demo's `data.json` is hand-authored static content. Use it as a reference for the JSON shape, not as a generator template.

## Navigation & Footer

Configure in each HTML page:

```html
<script>
window.SYMBIONT_CONFIG = {
  nav: {
    brand: "My Project",
    links: [
      { label: "Home", href: "index.html" },
      { label: "Status", href: "status.html" },
    ]
  },
  footer: "Built with Symbiont",
  dataPath: "data.json"
};
</script>
```

## MindMap Data Structure

```javascript
new MindMap("#container", {
  center: { label: "Root", sub: "Optional subtitle", color: "coral" },
  branches: [
    {
      label: "Branch 1",
      sub: "Description",
      color: "emerald",
      children: [
        { label: "Leaf", color: "cyan", href: "page.html", tooltip: "Click to navigate" }
      ]
    }
  ],
  layout: "radial",     // radial | tree-h | tree-v | cycle
  defaultExpanded: 2,   // levels to show initially
  animateOnView: true,  // animate when scrolled into view
});
```

## Available Colors

`coral` · `amber` · `lime` · `emerald` · `cyan` · `blue` · `indigo` · `violet` · `pink` · `rose`

## Auto-Refresh Data

Add to crontab:

```bash
*/30 * * * * cd /path/to/project && python3 generate.py
```
