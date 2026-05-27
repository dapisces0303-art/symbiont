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

1. Create `generate.py` using `symbiont.generator.core` helpers
2. Point it at your source files (markdown, YAML frontmatter, git log)
3. Output `data.json` in the same directory as your HTML
4. HTML pages automatically load it via `render.js`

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
