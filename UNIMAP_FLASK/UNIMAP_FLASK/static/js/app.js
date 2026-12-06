/* UNIMAP — жалпы интерфейс: жұлдызды фон, мәзір, іздеу, хабарламалар, анимациялар */
(function () {
  "use strict";
  const U = (window.UNIMAP = window.UNIMAP || {});
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Жұлдызды фон (canvas) ---------- */
  function starfield() {
    const canvas = document.getElementById("starfield");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    let stars = [], w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    function resize() {
      w = canvas.width = innerWidth * dpr;
      h = canvas.height = innerHeight * dpr;
      canvas.style.width = innerWidth + "px";
      canvas.style.height = innerHeight + "px";
      const count = Math.min(260, Math.floor((innerWidth * innerHeight) / 7000));
      stars = Array.from({ length: count }, () => ({
        x: Math.random() * w, y: Math.random() * h, r: (Math.random() * 1.3 + 0.2) * dpr,
        s: Math.random() * 0.25 + 0.03, t: Math.random() * Math.PI * 2,
        hue: Math.random() < 0.15 ? (Math.random() < 0.5 ? "167,139,250" : "103,232,249") : "255,255,255",
      }));
    }
    function frame() {
      ctx.clearRect(0, 0, w, h);
      for (const st of stars) {
        st.t += 0.02;
        st.y += st.s * dpr;
        if (st.y > h) { st.y = 0; st.x = Math.random() * w; }
        const a = 0.35 + Math.sin(st.t) * 0.3;
        ctx.beginPath();
        ctx.fillStyle = `rgba(${st.hue},${a})`;
        ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
        ctx.fill();
      }
      if (!reduceMotion) requestAnimationFrame(frame);
    }
    resize();
    addEventListener("resize", resize);
    frame();
  }

  /* ---------- Мобильді мәзір ---------- */
  function sidebar() {
    const toggle = document.getElementById("menuToggle");
    const backdrop = document.getElementById("backdrop");
    if (toggle) toggle.addEventListener("click", () => document.body.classList.toggle("nav-open"));
    if (backdrop) backdrop.addEventListener("click", () => document.body.classList.remove("nav-open"));
  }

  /* ---------- Бөлімдерді жылдам іздеу ---------- */
  function quickSearch() {
    const input = document.getElementById("quickSearch");
    const box = document.getElementById("searchResults");
    if (!input || !box || !U.nav) return;
    let focus = -1;
    function render() {
      const q = input.value.trim().toLowerCase();
      if (!q) { box.classList.remove("show"); return; }
      const hits = U.nav.filter((n) => n.label.toLowerCase().includes(q) || n.group.toLowerCase().includes(q));
      box.innerHTML = hits.length
        ? hits.map((n, i) => `<a href="${U.urls[n.endpoint]}" class="${i === focus ? "focus" : ""}"><i class="bi ${n.icon}"></i><span>${n.label}</span><small class="ms-auto muted">${n.group}</small></a>`).join("")
        : `<div class="p-3 muted small">Ештеңе табылмады</div>`;
      box.classList.add("show");
    }
    input.addEventListener("input", () => { focus = -1; render(); });
    input.addEventListener("keydown", (e) => {
      const links = box.querySelectorAll("a");
      if (e.key === "ArrowDown") { focus = Math.min(focus + 1, links.length - 1); render(); e.preventDefault(); }
      if (e.key === "ArrowUp") { focus = Math.max(focus - 1, 0); render(); e.preventDefault(); }
      if (e.key === "Enter" && links.length) { (links[focus] || links[0]).click(); }
      if (e.key === "Escape") { input.value = ""; render(); input.blur(); }
    });
    document.addEventListener("click", (e) => { if (!e.target.closest(".search")) box.classList.remove("show"); });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); input.focus(); }
    });
  }

  /* ---------- Toast ---------- */
  U.toast = function (msg, type = "info") {
    const stack = document.getElementById("toastStack");
    const icons = { success: "bi-check-circle-fill", danger: "bi-x-circle-fill", warning: "bi-exclamation-triangle-fill", info: "bi-info-circle-fill" };
    const el = document.createElement("div");
    el.className = `toast-u ${type}`;
    el.innerHTML = `<i class="bi ${icons[type] || icons.info}"></i><span></span>`;
    el.querySelector("span").textContent = msg;
    stack.appendChild(el);
    dismissLater(el);
  };
  function dismissLater(el) {
    setTimeout(() => { el.classList.add("out"); setTimeout(() => el.remove(), 400); }, 4200);
  }

  /* ---------- Анимациялар ---------- */
  function reveal() {
    const items = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) { items.forEach((i) => i.classList.add("in")); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en, idx) => {
        if (en.isIntersecting) {
          setTimeout(() => en.target.classList.add("in"), idx * 60);
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.08 });
    items.forEach((i) => io.observe(i));
    // Басып шығарғанда барлық блоктар көрінуі керек
    addEventListener("beforeprint", () => items.forEach((i) => i.classList.add("in")));
  }

  function counters() {
    document.querySelectorAll("[data-count]").forEach((el) => {
      const target = parseFloat(el.dataset.count);
      if (isNaN(target) || reduceMotion) return;
      const decimals = (el.dataset.count.split(".")[1] || "").length;
      const suffix = el.dataset.suffix || "";
      const start = performance.now(), dur = 1100;
      function step(now) {
        const p = Math.min((now - start) / dur, 1);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = (target * eased).toFixed(decimals) + suffix;
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    });
  }

  function bars() {
    requestAnimationFrame(() => {
      document.querySelectorAll(".bar > span[data-w]").forEach((s) => { s.style.width = s.dataset.w + "%"; });
    });
  }

  /* ---------- API көмекшісі ---------- */
  U.api = async function (url, options = {}) {
    const opts = Object.assign({ headers: {} }, options);
    opts.headers["X-CSRF-Token"] = U.csrf;
    if (opts.json !== undefined) {
      opts.method = opts.method || "POST";
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.json);
      delete opts.json;
    }
    const res = await fetch(url, opts);
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.json();
  };

  /* ---------- Chart.js ортақ стилі ---------- */
  U.chartDefaults = function () {
    if (!window.Chart) return;
    Chart.defaults.color = "#9ba5d1";
    Chart.defaults.font.family = "Inter, Segoe UI, system-ui, sans-serif";
    Chart.defaults.borderColor = "rgba(160,175,255,.1)";
    Chart.defaults.plugins.legend.labels.usePointStyle = true;
    Chart.defaults.plugins.tooltip.backgroundColor = "rgba(12,16,48,.95)";
    Chart.defaults.plugins.tooltip.borderColor = "rgba(160,175,255,.3)";
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.maintainAspectRatio = false;
  };
  U.gradient = function (ctx, c1, c2) {
    const g = ctx.createLinearGradient(0, 0, 0, ctx.canvas.clientHeight || 300);
    g.addColorStop(0, c1);
    g.addColorStop(1, c2);
    return g;
  };
  U.escape = function (s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  };

  /* ---------- Растау қажет формалар ---------- */
  function confirms() {
    document.addEventListener("submit", (e) => {
      const msg = e.target.dataset.confirm;
      if (msg && !window.confirm(msg)) e.preventDefault();
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    starfield();
    sidebar();
    quickSearch();
    reveal();
    counters();
    bars();
    confirms();
    U.chartDefaults();
    document.querySelectorAll("#toastStack .toast-u").forEach(dismissLater);
  });
})();
