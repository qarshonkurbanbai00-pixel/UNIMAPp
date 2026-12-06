/* Аналитика беті: /api/stats/analytics деректерінен 5 график */
document.addEventListener("DOMContentLoaded", async () => {
  const U = window.UNIMAP;
  const PALETTE = ["#7c5cff", "#22d3ee", "#f472b6", "#34d399", "#60a5fa", "#fbbf24", "#fb923c", "#a3e635"];
  let d;
  try { d = await U.api("/api/stats/analytics"); } catch (e) { U.toast("Аналитика деректері жүктелмеді", "danger"); return; }

  const dctx = document.getElementById("cDist").getContext("2d");
  new Chart(dctx, {
    type: "bar",
    data: { labels: d.distribution.labels, datasets: [{ label: "Бағалар саны", data: d.distribution.values,
      backgroundColor: d.distribution.labels.map((v) => (v >= 8 ? "#34d399cc" : v >= 5 ? "#fbbf24cc" : "#f87171cc")), borderRadius: 8 }] },
    options: { plugins: { legend: { display: false } }, scales: { x: { title: { display: true, text: "Баға (1–10)" }, grid: { display: false } }, y: { beginAtZero: true } } },
  });

  new Chart(document.getElementById("cHw"), {
    type: "bar",
    data: { labels: d.homework.labels, datasets: [{ label: "Орындалуы, %", data: d.homework.values,
      backgroundColor: d.homework.colors.map((c) => c + "cc"), borderRadius: 8 }] },
    options: { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { min: 0, max: 100 } } },
  });

  new Chart(document.getElementById("cClubs"), {
    type: "doughnut",
    data: { labels: d.clubs.labels, datasets: [{ data: d.clubs.values, backgroundColor: PALETTE, borderWidth: 0, hoverOffset: 10 }] },
    options: { cutout: "62%", plugins: { legend: { position: "bottom", labels: { boxWidth: 8, font: { size: 11 } } } } },
  });

  new Chart(document.getElementById("cClass"), {
    type: "bar",
    data: { labels: d.class_avgs.labels, datasets: [{ label: "Орташа балл", data: d.class_avgs.values,
      backgroundColor: PALETTE.map((c) => c + "cc"), borderRadius: 10, maxBarThickness: 46 }] },
    options: { plugins: { legend: { display: false } }, scales: { y: { min: 5, max: 10 }, x: { grid: { display: false } } } },
  });

  const actx = document.getElementById("cAtt").getContext("2d");
  new Chart(actx, {
    type: "bar",
    data: { labels: d.attendance.labels, datasets: [{ label: "Қатысу, %", data: d.attendance.values,
      backgroundColor: U.gradient(actx, "rgba(244,114,182,.9)", "rgba(124,92,255,.35)"), borderRadius: 10, maxBarThickness: 46 }] },
    options: { plugins: { legend: { display: false } }, scales: { y: { min: 80, max: 100 }, x: { grid: { display: false } } } },
  });
});
