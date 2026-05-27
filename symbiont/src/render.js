// Symbiont · Shared render logic
// Load data.json + inject into data-bind nodes + scroll reveal + nav active

(function () {
  const cfg = window.SYMBIONT_CONFIG || {};

  // 1. Nav active
  document.querySelectorAll(".nav-links a").forEach((a) => {
    const path = location.pathname.split("/").pop() || "index.html";
    if (a.getAttribute("href") === path) a.classList.add("active");
  });

  // 2. Scroll reveal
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

  // 3. Load data.json + dispatch event
  (async function () {
    const dataPath = cfg.dataPath || "data.json";
    try {
      const res = await fetch(dataPath + "?t=" + Date.now());
      const data = await res.json();
      window.SYMBIONT_DATA = data;
      document.dispatchEvent(new CustomEvent("symbiont:ready", { detail: data }));

      // 4. data-bind injection
      document.querySelectorAll("[data-bind]").forEach((el) => {
        const key = el.getAttribute("data-bind");
        const val = resolvePath(data, key);
        if (val !== undefined) el.textContent = val;
      });

      // 5. Generated timestamp
      document.querySelectorAll("[data-generated]").forEach((el) => {
        el.textContent = data.generated_at;
      });
    } catch (err) {
      console.error("[symbiont] Failed to load data.json:", err);
      document.querySelectorAll("[data-bind]").forEach((el) => {
        el.textContent = "—";
      });
    }
  })();

  // 6. Inject nav + footer from config
  window.addEventListener("DOMContentLoaded", () => {
    const navSlot = document.getElementById("nav-slot");
    if (navSlot && cfg.nav) navSlot.outerHTML = buildNav(cfg.nav);

    const footSlot = document.getElementById("footer-slot");
    if (footSlot && cfg.footer !== undefined) footSlot.outerHTML = buildFooter(cfg.footer);
  });
})();

function resolvePath(obj, path) {
  return path.split(".").reduce((o, k) => (o == null ? undefined : o[k]), obj);
}

function buildNav(navCfg) {
  const brand = navCfg.brand || "Symbiont";
  const links = (navCfg.links || []).map((l) =>
    `<a href="${l.href}">${l.label}</a>`
  ).join("\n      ");
  return `<nav class="nav">
  <div class="nav-inner">
    <div class="nav-brand">
      <span class="dot"></span>
      <a href="index.html">${brand}</a>
    </div>
    <div class="nav-links">
      ${links}
    </div>
  </div>
</nav>`;
}

function buildFooter(footerCfg) {
  if (typeof footerCfg === "string") {
    return `<footer class="footer">
  <div class="container">
    <div class="footer-meta">
      <span>${footerCfg}</span>
    </div>
  </div>
</footer>`;
  }
  const items = (footerCfg.items || []).map((i) => `<span>${i}</span>`).join("\n      ");
  return `<footer class="footer">
  <div class="container">
    <div class="footer-meta">
      ${items}
    </div>
  </div>
</footer>`;
}
