/* Күнтізбе: айлық тор, /api/events деректері, күнді таңдау, іс-шараны өшіру */
document.addEventListener("DOMContentLoaded", () => {
  const U = window.UNIMAP;
  const MONTHS = ["Қаңтар", "Ақпан", "Наурыз", "Сәуір", "Мамыр", "Маусым", "Шілде", "Тамыз", "Қыркүйек", "Қазан", "Қараша", "Желтоқсан"];
  const grid = document.getElementById("calGrid");
  const pad = (n) => String(n).padStart(2, "0");
  const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  let [y, m] = window.CAL.month.split("-").map(Number);
  if (!y || !m) { const t = new Date(); y = t.getFullYear(); m = t.getMonth() + 1; }
  let events = [], selected = null;

  async function load() {
    const first = new Date(y, m - 1, 1);
    const startOffset = (first.getDay() + 6) % 7; // дүйсенбіден бастау
    const start = new Date(y, m - 1, 1 - startOffset);
    const end = new Date(start); end.setDate(start.getDate() + 41);
    document.getElementById("monthTitle").textContent = `${MONTHS[m - 1]} ${y}`;
    try {
      events = await U.api(`/api/events?start=${iso(start)}&end=${iso(end)}`);
    } catch (e) { events = []; U.toast("Іс-шараларды жүктеу мүмкін болмады", "danger"); }
    grid.innerHTML = "";
    for (let i = 0; i < 42; i++) {
      const d = new Date(start); d.setDate(start.getDate() + i);
      const key = iso(d);
      const evs = events.filter((e) => e.date === key);
      const cell = document.createElement("div");
      cell.className = "cal-cell" + (d.getMonth() !== m - 1 ? " other" : "") + (key === window.CAL.today ? " today" : "") + (key === selected ? " selected" : "");
      cell.tabIndex = 0;
      cell.innerHTML = `<div class="d">${d.getDate()}</div>` + evs.slice(0, 3).map((e) =>
        `<div class="cal-ev" style="--c:${U.escape(e.color)}" title="${U.escape(e.title)}">${U.escape(e.title)}</div>`).join("") +
        (evs.length > 3 ? `<div class="small muted">+${evs.length - 3}</div>` : "");
      cell.addEventListener("click", () => select(key));
      cell.addEventListener("keydown", (e) => { if (e.key === "Enter") select(key); });
      grid.appendChild(cell);
    }
    if (selected) showDay(selected);
  }

  function select(key) {
    selected = key;
    document.getElementById("newDate").value = key;
    grid.querySelectorAll(".cal-cell").forEach((c) => c.classList.remove("selected"));
    load();
  }

  function showDay(key) {
    const [yy, mm, dd] = key.split("-").map(Number);
    document.getElementById("dayTitle").innerHTML = `<i class="bi bi-calendar-day me-2"></i>${dd} ${MONTHS[mm - 1].toLowerCase()} ${yy}`;
    const list = events.filter((e) => e.date === key);
    const box = document.getElementById("dayEvents");
    if (!list.length) { box.innerHTML = "Бұл күні іс-шара жоқ. Төмендегі формадан қосуға болады."; return; }
    box.classList.remove("muted");
    box.innerHTML = '<ul class="list-u">' + list.map((e) => `<li class="align-items-start">
      <span class="chip dot" style="--c:${U.escape(e.color)}">${U.escape(e.label)}</span>
      <div class="flex-grow-1"><div class="fw-semibold text-white">${U.escape(e.title)}</div><div class="muted">${U.escape(e.time || "Күні бойы")} · ${U.escape(e.description || "")}</div></div>
      <button class="icon-btn" style="width:32px;height:32px" data-del="${e.id}" title="Өшіру"><i class="bi bi-trash"></i></button></li>`).join("") + "</ul>";
    box.querySelectorAll("[data-del]").forEach((b) => b.addEventListener("click", () => {
      const f = document.getElementById("delForm");
      f.action = `/calendar/${b.dataset.del}/delete`;
      if (window.confirm(f.dataset.confirm)) f.submit();
    }));
  }

  document.getElementById("prevM").onclick = () => { m--; if (m < 1) { m = 12; y--; } load(); };
  document.getElementById("nextM").onclick = () => { m++; if (m > 12) { m = 1; y++; } load(); };
  document.getElementById("todayBtn").onclick = () => { const t = new Date(); y = t.getFullYear(); m = t.getMonth() + 1; selected = window.CAL.today; load(); };
  selected = window.CAL.month === window.CAL.today.slice(0, 7) ? window.CAL.today : null;
  load();
});
