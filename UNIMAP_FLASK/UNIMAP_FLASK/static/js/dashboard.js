/* Dashboard: 3D планета + Chart.js графиктері */
document.addEventListener("DOMContentLoaded", async () => {
  const U = window.UNIMAP;
  U.heroPlanet(document.getElementById("heroCanvas"));

  try {
    const data = await U.api("/api/stats/dashboard");

    const sctx = document.getElementById("subjectsChart").getContext("2d");
    new Chart(sctx, {
      type: "bar",
      data: {
        labels: data.subjects.labels,
        datasets: [{
          label: "Орташа балл",
          data: data.subjects.values,
          backgroundColor: data.subjects.colors.map((c) => c + "cc"),
          hoverBackgroundColor: data.subjects.colors,
          borderRadius: 10,
          borderSkipped: false,
          maxBarThickness: 38,
        }],
      },
      options: {
        plugins: { legend: { display: false } },
        scales: { y: { min: 0, max: 10, ticks: { stepSize: 2 } }, x: { grid: { display: false } } },
        animation: { duration: 1200, easing: "easeOutQuart" },
      },
    });

    const actx = document.getElementById("attendanceChart").getContext("2d");
    new Chart(actx, {
      type: "line",
      data: {
        labels: data.attendance.labels,
        datasets: [{
          label: "Қатысу, %",
          data: data.attendance.values,
          borderColor: "#22d3ee",
          backgroundColor: U.gradient(actx, "rgba(34,211,238,.35)", "rgba(34,211,238,0)"),
          fill: true,
          tension: 0.35, cubicInterpolationMode: "monotone",
          pointRadius: 0,
          pointHoverRadius: 6,
          borderWidth: 3,
        }],
      },
      options: {
        plugins: { legend: { display: false } },
        interaction: { intersect: false, mode: "index" },
        scales: { y: { suggestedMin: 80, max: 100 }, x: { grid: { display: false }, ticks: { maxTicksLimit: 7 } } },
      },
    });
  } catch (e) {
    U.toast("Графиктер деректерін жүктеу мүмкін болмады", "danger");
  }
});
