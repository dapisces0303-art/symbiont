/* 彗行展示页 · 通用思维导图组件
 *
 * 用法：
 *   new MindMap(container, {
 *     center: { label, sub, color },
 *     branches: [{ label, sub, color, children: [...] }],
 *     layout: "radial" | "tree-h" | "tree-v" | "cycle",
 *     defaultExpanded: 1,   // 默认展开几级（0=只看中心 · 1=展开一级 · 99=全展开）
 *     animateOnView: true,  // 进入视口自动播放出场动画
 *   });
 *
 * 渐进披露：点击节点切换其子节点的显示；ESC 收起全部；空格全展开。
 */

class MindMap {
  constructor(container, opts) {
    this.container = typeof container === "string" ? document.querySelector(container) : container;
    this.opts = Object.assign({
      layout: "tree-h",
      defaultExpanded: 1,
      nodeGap: 20,
      levelGap: 220,
      animateOnView: true,
      nodeWidth: 200,
      nodeHeight: 56,
      curve: 0.5,
    }, opts);

    this.root = this._buildTree(opts.center, opts.branches || [], 0);
    this._assignExpanded(this.root, this.opts.defaultExpanded);
    this._render();
    if (this.opts.animateOnView) this._observeViewport();
  }

  _buildTree(centerData, branches, depth) {
    const node = {
      ...centerData,
      depth,
      id: "n" + Math.random().toString(36).slice(2, 8),
      children: [],
      _expanded: false,
    };
    for (const b of branches) {
      node.children.push(this._buildTree(b, b.children || [], depth + 1));
    }
    return node;
  }

  _assignExpanded(node, levels) {
    node._expanded = node.depth < levels;
    node.children.forEach((c) => this._assignExpanded(c, levels));
  }

  _render() {
    this.container.innerHTML = "";
    this.container.classList.add("mm-container");
    const wrapper = document.createElement("div");
    wrapper.className = "mm-wrap mm-layout-" + this.opts.layout;
    this.container.appendChild(wrapper);
    this.wrapper = wrapper;

    this.svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    this.svg.setAttribute("class", "mm-svg");
    this.svg.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    wrapper.appendChild(this.svg);

    this.linesGroup = document.createElementNS("http://www.w3.org/2000/svg", "g");
    this.linesGroup.setAttribute("class", "mm-lines");
    this.svg.appendChild(this.linesGroup);

    this.nodesLayer = document.createElement("div");
    this.nodesLayer.className = "mm-nodes-layer";
    wrapper.appendChild(this.nodesLayer);

    this._layoutTree();
    this._renderNodes();
    this._renderLines();

    window.addEventListener("resize", () => this._reflow());
  }

  // 简化版 tidy-tree 布局：水平方向
  _layoutTree() {
    const visibleNodes = (n) => n._expanded ? [n, ...n.children.flatMap(visibleNodes)] : [n];
    const all = visibleNodes(this.root);
    // 重置位置
    all.forEach((n) => { n.x = 0; n.y = 0; });

    const layout = this.opts.layout;
    if (layout === "tree-h" || layout === "tree-v") {
      this._layoutHV();
    } else if (layout === "radial") {
      this._layoutRadial();
    } else if (layout === "cycle") {
      this._layoutCycle();
    } else {
      this._layoutHV();
    }
  }

  _layoutHV() {
    // 给每个 expanded 节点的子树分配竖直空间
    const horizontal = this.opts.layout === "tree-h";
    const calcSize = (n) => {
      if (!n._expanded || !n.children.length) {
        n._size = 1;
        return 1;
      }
      n._size = n.children.reduce((s, c) => s + calcSize(c), 0);
      return n._size;
    };
    calcSize(this.root);

    const place = (n, level, baseAcross) => {
      n._level = level;
      // 横向树：x = level * levelGap； y = 居中
      if (horizontal) {
        n._px = level * this.opts.levelGap;
        n._py = (baseAcross + n._size / 2) * (this.opts.nodeHeight + this.opts.nodeGap);
      } else {
        n._px = (baseAcross + n._size / 2) * (this.opts.nodeWidth + this.opts.nodeGap);
        n._py = level * (this.opts.nodeHeight + this.opts.nodeGap + 30);
      }
      if (n._expanded) {
        let acc = baseAcross;
        n.children.forEach((c) => {
          place(c, level + 1, acc);
          acc += c._size;
        });
      }
    };
    place(this.root, 0, 0);

    // 计算容器尺寸
    const visible = this._visibleNodes();
    let maxX = 0, maxY = 0, minX = 0, minY = 0;
    visible.forEach((n) => {
      maxX = Math.max(maxX, n._px); minX = Math.min(minX, n._px);
      maxY = Math.max(maxY, n._py); minY = Math.min(minY, n._py);
    });
    const padX = this.opts.nodeWidth / 2 + 30;
    const padY = this.opts.nodeHeight / 2 + 30;
    this._bounds = {
      w: maxX - minX + padX * 2,
      h: maxY - minY + padY * 2,
      offsetX: -minX + padX,
      offsetY: -minY + padY,
    };
  }

  _layoutRadial() {
    const ringGap = 160;
    this.root._px = 0; this.root._py = 0; this.root._level = 0;
    const place = (n, level, startAngle, endAngle, parent) => {
      if (!n._expanded) return;
      const r = level * ringGap;
      const angles = n.children.length;
      const sweep = endAngle - startAngle;
      n.children.forEach((c, i) => {
        const a = startAngle + sweep * (i + 0.5) / angles;
        c._level = level + 1;
        c._angle = a;
        c._px = Math.cos(a) * (level + 1) * ringGap;
        c._py = Math.sin(a) * (level + 1) * ringGap;
        place(c, level + 1, startAngle + sweep * i / angles, startAngle + sweep * (i + 1) / angles, c);
      });
    };
    place(this.root, 0, -Math.PI / 2, Math.PI * 1.5);

    const visible = this._visibleNodes();
    let maxR = 0;
    visible.forEach((n) => {
      maxR = Math.max(maxR, Math.abs(n._px), Math.abs(n._py));
    });
    const pad = this.opts.nodeWidth / 2 + 60;
    this._bounds = {
      w: maxR * 2 + pad * 2,
      h: maxR * 2 + pad * 2,
      offsetX: maxR + pad,
      offsetY: maxR + pad,
    };
  }

  _layoutCycle() {
    // 环形：所有顶级 children 围成圆圈，center 在中心
    const r = Math.max(160, this.root.children.length * 32);
    this.root._px = 0; this.root._py = 0; this.root._level = 0;
    const n = this.root.children.length;
    this.root.children.forEach((c, i) => {
      const a = -Math.PI / 2 + (Math.PI * 2 * i / n);
      c._level = 1;
      c._angle = a;
      c._px = Math.cos(a) * r;
      c._py = Math.sin(a) * r;
    });
    const pad = this.opts.nodeWidth / 2 + 60;
    this._bounds = {
      w: r * 2 + pad * 2,
      h: r * 2 + pad * 2,
      offsetX: r + pad,
      offsetY: r + pad,
    };
  }

  _visibleNodes() {
    const out = [];
    const walk = (n) => {
      out.push(n);
      if (n._expanded) n.children.forEach(walk);
    };
    walk(this.root);
    return out;
  }

  _renderNodes() {
    this.svg.setAttribute("width", this._bounds.w);
    this.svg.setAttribute("height", this._bounds.h);
    this.svg.setAttribute("viewBox", `0 0 ${this._bounds.w} ${this._bounds.h}`);
    this.wrapper.style.minHeight = this._bounds.h + "px";

    this.nodesLayer.innerHTML = "";
    this.nodesLayer.style.width = this._bounds.w + "px";
    this.nodesLayer.style.height = this._bounds.h + "px";

    const visible = this._visibleNodes();
    visible.forEach((n, i) => {
      const el = document.createElement("div");
      el.className = `mm-node mm-level-${n._level || 0}`;
      if (n.color) el.classList.add("mm-color-" + n.color);
      if (n.children.length) el.classList.add("mm-has-children");
      if (n._expanded && n.children.length) el.classList.add("mm-expanded");
      if (n.kind) el.classList.add("mm-kind-" + n.kind);

      el.style.left = (n._px + this._bounds.offsetX) + "px";
      el.style.top = (n._py + this._bounds.offsetY) + "px";
      el.style.transitionDelay = (i * 30) + "ms";

      const label = document.createElement("div");
      label.className = "mm-label";
      label.textContent = n.label || "";
      el.appendChild(label);

      if (n.sub) {
        const sub = document.createElement("div");
        sub.className = "mm-sub";
        sub.textContent = n.sub;
        el.appendChild(sub);
      }

      if (n.children.length) {
        const dot = document.createElement("div");
        dot.className = "mm-toggle";
        dot.textContent = n._expanded ? "−" : "+";
        el.appendChild(dot);
      }

      el.addEventListener("click", (e) => {
        e.stopPropagation();
        if (!n.children.length) {
          if (n.href) window.location.href = n.href;
          return;
        }
        n._expanded = !n._expanded;
        this._reflow();
      });

      if (n.tooltip) {
        el.title = n.tooltip;
      }

      this.nodesLayer.appendChild(el);
      n._el = el;
    });

    requestAnimationFrame(() => {
      visible.forEach((n) => n._el && n._el.classList.add("mm-in"));
    });
  }

  _renderLines() {
    while (this.linesGroup.firstChild) this.linesGroup.removeChild(this.linesGroup.firstChild);
    const visible = this._visibleNodes();
    const horizontal = this.opts.layout === "tree-h";

    visible.forEach((n, i) => {
      if (!n._expanded) return;
      n.children.forEach((c) => {
        const x1 = n._px + this._bounds.offsetX;
        const y1 = n._py + this._bounds.offsetY;
        const x2 = c._px + this._bounds.offsetX;
        const y2 = c._py + this._bounds.offsetY;

        const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
        const cx = (x1 + x2) / 2;
        let d;
        if (this.opts.layout === "radial" || this.opts.layout === "cycle") {
          d = `M ${x1} ${y1} Q ${(x1 + x2) / 2} ${(y1 + y2) / 2}, ${x2} ${y2}`;
        } else if (horizontal) {
          d = `M ${x1} ${y1} C ${cx} ${y1}, ${cx} ${y2}, ${x2} ${y2}`;
        } else {
          d = `M ${x1} ${y1} C ${x1} ${(y1 + y2) / 2}, ${x2} ${(y1 + y2) / 2}, ${x2} ${y2}`;
        }
        path.setAttribute("d", d);
        path.setAttribute("class", "mm-line mm-line-l" + (n._level || 0));
        const len = path.getTotalLength();
        path.style.strokeDasharray = len;
        path.style.strokeDashoffset = len;
        path.style.transitionDelay = (i * 30 + 100) + "ms";
        this.linesGroup.appendChild(path);
        requestAnimationFrame(() => { path.style.strokeDashoffset = "0"; });
      });
    });
  }

  _reflow() {
    this._layoutTree();
    this._renderNodes();
    this._renderLines();
  }

  _observeViewport() {
    if (!("IntersectionObserver" in window)) return;
    this.wrapper.classList.add("mm-pre-anim");
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          this.wrapper.classList.add("mm-playing");
          io.disconnect();
        }
      });
    }, { threshold: 0.1 });
    io.observe(this.wrapper);
  }

  expandAll() {
    const walk = (n) => { n._expanded = true; n.children.forEach(walk); };
    walk(this.root); this._reflow();
  }

  collapseAll() {
    const walk = (n, d) => { n._expanded = d === 0; n.children.forEach((c) => walk(c, d + 1)); };
    walk(this.root, 0); this._reflow();
  }
}

window.MindMap = MindMap;

// 全局键盘控制（最后一个生效的 MindMap）
let _currentMM = null;
const _origCtor = MindMap.prototype.constructor;
const _origRender = MindMap.prototype._render;
MindMap.prototype._render = function () {
  _origRender.call(this);
  _currentMM = this;
};
document.addEventListener("keydown", (e) => {
  if (!_currentMM) return;
  if (e.key === "Escape") _currentMM.collapseAll();
  if (e.key === " ") { e.preventDefault(); _currentMM.expandAll(); }
});
