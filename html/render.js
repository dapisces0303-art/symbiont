// 彗行展示页 · 共享渲染逻辑
// 加载 data.json + 注入到页面 data-bind 节点 + 滚动渐入 + 导航 active

(async function () {
  const path = location.pathname.split("/").pop() || "index.html";

  // 1. 导航 active
  document.querySelectorAll(".nav-links a").forEach((a) => {
    if (a.getAttribute("href") === path) a.classList.add("active");
  });

  // 2. 滚动渐入
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          io.unobserve(e.target);
        }
      });
    },
    { threshold: 0.08, rootMargin: "0px 0px -40px 0px" }
  );
  document.querySelectorAll(".reveal").forEach((el) => io.observe(el));

  // 3. 加载 data.json + 触发渲染
  try {
    const res = await fetch("data.json?t=" + Date.now());
    const data = await res.json();
    window.HUIXING_DATA = data;
    document.dispatchEvent(new CustomEvent("huixing:ready", { detail: data }));

    // 4. 通用 data-bind 注入（简单 key 路径）
    document.querySelectorAll("[data-bind]").forEach((el) => {
      const key = el.getAttribute("data-bind");
      const val = resolvePath(data, key);
      if (val !== undefined) el.textContent = val;
    });

    // 5. 更新生成时间
    document.querySelectorAll("[data-generated]").forEach((el) => {
      el.textContent = data.generated_at;
    });
  } catch (err) {
    console.error("[huixing] 加载 data.json 失败：", err);
    document.querySelectorAll("[data-bind]").forEach((el) => {
      el.textContent = "—";
    });
  }
})();

function resolvePath(obj, path) {
  return path.split(".").reduce((o, k) => (o == null ? undefined : o[k]), obj);
}

// 通用导航 HTML（每个页面 include）
window.HUIXING_NAV = `
<nav class="nav">
  <div class="nav-inner">
    <div class="nav-brand">
      <span class="dot"></span>
      <a href="index.html">彗行</a>
    </div>
    <div class="nav-links">
      <a href="index.html">全景</a>
      <a href="automation.html">自动化矩阵</a>
      <a href="metabolism.html">代谢</a>
      <a href="collaboration.html">协作</a>
      <a href="evolution.html">演进</a>
      <a href="skills-agents.html">skill / agent</a>
      <a href="status.html">状态</a>
    </div>
  </div>
</nav>`;

// 通用 Footer HTML
window.HUIXING_FOOTER = `
<footer class="footer">
  <div class="container">
    <div class="footer-meta">
      <span><span class="footer-dot"></span>体系活体 · 持续代谢中</span>
      <span>数据快照 · <code data-generated>—</code></span>
      <span>同步机制 · <code>html/generate.py</code> ← <code>git log</code> + 源 .md</span>
      <span><a href="https://gitee.com/dapisces/me" target="_blank">仓库</a></span>
    </div>
  </div>
</footer>`;

// 注入导航 + 页脚（页面里只需放占位 div）
window.addEventListener("DOMContentLoaded", () => {
  const navSlot = document.getElementById("nav-slot");
  if (navSlot) navSlot.outerHTML = window.HUIXING_NAV;
  const footSlot = document.getElementById("footer-slot");
  if (footSlot) footSlot.outerHTML = window.HUIXING_FOOTER;
});
