/* Smart Navigator: SVG қабат жоспары, маршрут құру, 3D ғимарат */
document.addEventListener("DOMContentLoaded", () => {
  const U = window.UNIMAP;
  const { rooms, target, start } = window.NAV_DATA;
  const svg = document.getElementById("mapSvg");
  const NS = "http://www.w3.org/2000/svg";
  const CORRIDOR_Y = 220, STAIRS_X = 500, PX_TO_M = 0.06;
  const KIND = { class: "Сынып", lab: "Зертхана", office: "Кеңсе", service: "Қызмет", stairs: "Баспалдақ", entrance: "Кіреберіс", hall: "Зал / демалыс", sport: "Спорт", library: "Кітапхана" };
  const byCode = Object.fromEntries(rooms.map((r) => [r.code, r]));
  let floor = 1, route = null, selected = null;
  const building = U.building3d(document.getElementById("building3d"));

  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  };
  const door = (r) => ({ x: r.x + r.w / 2, y: r.y < 200 ? r.y + r.h : r.y });
  const center = (r) => ({ x: r.x + r.w / 2, y: r.y + r.h / 2 });

  /* ---------- Маршрут есептеу ---------- */
  function computeRoute(a, b) {
    const legs = {};
    const da = door(a), db = door(b);
    if (a.floor === b.floor) {
      legs[a.floor] = [center(a), da, { x: da.x, y: CORRIDOR_Y }, { x: db.x, y: CORRIDOR_Y }, db, center(b)];
    } else {
      const sa = byCode["S" + a.floor], sb = byCode["S" + b.floor];
      legs[a.floor] = [center(a), da, { x: da.x, y: CORRIDOR_Y }, { x: STAIRS_X, y: CORRIDOR_Y }, door(sa), center(sa)];
      const step = a.floor < b.floor ? 1 : -1;
      for (let f = a.floor + step; f !== b.floor; f += step) legs[f] = [center(byCode["S" + f])];
      legs[b.floor] = [center(sb), door(sb), { x: STAIRS_X, y: CORRIDOR_Y }, { x: db.x, y: CORRIDOR_Y }, db, center(b)];
    }
    let px = 0;
    Object.values(legs).forEach((pts) => { for (let i = 1; i < pts.length; i++) px += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); });
    const floors = Math.abs(a.floor - b.floor);
    const meters = Math.round(px * PX_TO_M + floors * 8);
    const seconds = Math.round(meters / 1.2 + floors * 15);

    const dir = (x1, x2) => (x2 > x1 ? "оңға" : "солға");
    const steps = [];
    steps.push(a.kind === "entrance" ? "Кіреберістен дәлізге өтіңіз."
      : `${a.name}${a.code.length <= 3 ? ` (${a.code})` : ""} бөлмесінен дәлізге шығыңыз.`);
    if (a.floor !== b.floor) {
      if (Math.abs(da.x - STAIRS_X) > 5) steps.push(`Дәлізбен ${dir(da.x, STAIRS_X)} шамамен ${Math.round(Math.abs(da.x - STAIRS_X) * PX_TO_M)} м жүріп, баспалдаққа жетіңіз.`);
      steps.push(`Баспалдақпен ${b.floor}-қабатқа ${b.floor > a.floor ? "көтеріліңіз" : "түсіңіз"}.`);
      if (Math.abs(db.x - STAIRS_X) > 5) steps.push(`Дәлізбен ${dir(STAIRS_X, db.x)} шамамен ${Math.round(Math.abs(db.x - STAIRS_X) * PX_TO_M)} м жүріңіз.`);
    } else if (Math.abs(da.x - db.x) > 5) {
      steps.push(`Дәлізбен ${dir(da.x, db.x)} шамамен ${Math.round(Math.abs(da.x - db.x) * PX_TO_M)} м жүріңіз.`);
    }
    steps.push(`${b.code.length <= 3 ? b.code + " — " : ""}${b.name}: дәліздің ${b.y < 200 ? "жоғарғы (солтүстік)" : "төменгі (оңтүстік)"} жағында.`);
    return { a, b, legs, meters, seconds, steps };
  }

  /* ---------- Сурет салу ---------- */
  function draw() {
    svg.innerHTML = "";
    const defs = el("defs", {}, svg);
    const g = el("linearGradient", { id: "routeGrad", x1: "0", x2: "1" }, defs);
    el("stop", { offset: "0", "stop-color": "#34d399" }, g);
    el("stop", { offset: "1", "stop-color": "#22d3ee" }, g);

    el("rect", { x: 10, y: 10, width: 980, height: 420, rx: 22, fill: "rgba(255,255,255,.02)", stroke: "rgba(160,175,255,.25)" }, svg);
    el("rect", { class: "corridor", x: 20, y: 195, width: 960, height: 50, rx: 12 }, svg);
    const ct = el("text", { x: 30, y: 225, class: "name" }, svg);
    ct.textContent = `ДӘЛІЗ · ${floor}-ҚАБАТ`;

    rooms.filter((r) => r.floor === floor).forEach((r) => {
      const grp = el("g", { class: `room k-${r.kind}`, tabindex: 0, role: "button", "aria-label": `${r.code} ${r.name}` }, svg);
      if (selected && selected.code === r.code) grp.classList.add("sel");
      if (route && route.a.code === r.code) grp.classList.add("start");
      if (route && route.b.code === r.code) grp.classList.add("sel");
      el("rect", { x: r.x, y: r.y, width: r.w, height: r.h }, grp);
      const code = el("text", { x: r.x + r.w / 2, y: r.y + r.h / 2 - 4, "text-anchor": "middle", class: "code" }, grp);
      code.textContent = r.kind === "stairs" ? "⇅" : r.code.length <= 3 ? r.code : "";
      const name = el("text", { x: r.x + r.w / 2, y: r.y + r.h / 2 + 18, "text-anchor": "middle", class: "name" }, grp);
      name.textContent = r.name;
      const d = door(r);
      el("rect", { x: d.x - 14, y: d.y - 3, width: 28, height: 6, rx: 3, fill: "rgba(34,211,238,.6)" }, grp);
      grp.addEventListener("click", () => selectRoom(r));
      grp.addEventListener("keydown", (e) => { if (e.key === "Enter") selectRoom(r); });
    });

    if (route && route.legs[floor]) {
      const pts = route.legs[floor];
      if (pts.length > 1) {
        el("polyline", { class: "route-line", points: pts.map((p) => `${p.x},${p.y}`).join(" ") }, svg);
      }
      const last = pts[pts.length - 1], first = pts[0];
      const isEnd = route.b.floor === floor;
      el("circle", { cx: first.x, cy: first.y, r: 9, fill: route.a.floor === floor ? "#34d399" : "#fbbf24" }, svg);
      el("circle", { cx: last.x, cy: last.y, r: 10, fill: isEnd ? "#22d3ee" : "#fbbf24", class: "pulse-dot", opacity: 0.6 }, svg);
      el("circle", { cx: last.x, cy: last.y, r: 8, fill: isEnd ? "#22d3ee" : "#fbbf24" }, svg);
    }
    document.querySelectorAll("#floorTabs button").forEach((b) => {
      const f = +b.dataset.floor;
      b.classList.toggle("active", f === floor);
      b.innerHTML = `${f}-қабат${route && route.legs[f] ? ' <i class="bi bi-dot"></i>' : ""}`;
    });
    if (building) building.setFloor(floor);
  }

  function setFloor(f) { floor = f; draw(); }

  function selectRoom(r) {
    selected = r;
    const info = document.getElementById("roomInfo");
    const parts = [
      `<div class="d-flex align-items-center gap-2 mb-2"><span class="chip">${U.escape(r.code)}</span><b class="text-white">${U.escape(r.name)}</b></div>`,
      `<div>${r.floor}-қабат · ${KIND[r.kind] || r.kind}</div>`,
    ];
    if (r.teacher) parts.push(`<div class="mt-1"><i class="bi bi-person me-1"></i>${U.escape(r.teacher)}</div>`);
    (r.clubs || []).forEach((c) => parts.push(`<div class="mt-1"><i class="bi bi-stars me-1"></i>${U.escape(c)}</div>`));
    parts.push(`<div class="d-flex gap-2 mt-3"><button class="btn-u sm" id="goHere"><i class="bi bi-geo"></i>Мұнда бару</button>
      <button class="btn-u sm ghost" id="fromHere"><i class="bi bi-record-circle"></i>Осы жерден</button></div>`);
    info.innerHTML = parts.join("");
    info.classList.remove("muted");
    document.getElementById("goHere").onclick = () => { toSel.value = r.code; buildRoute(); };
    document.getElementById("fromHere").onclick = () => { fromSel.value = r.code; buildRoute(); };
    draw();
  }

  /* ---------- Басқару ---------- */
  const fromSel = document.getElementById("fromSel"), toSel = document.getElementById("toSel");
  const options = rooms.filter((r) => r.kind !== "stairs")
    .map((r) => `<option value="${U.escape(r.code)}">${r.floor}-қ · ${U.escape(r.code.length <= 3 ? r.code + " " : "")}${U.escape(r.name)}</option>`).join("");
  fromSel.innerHTML = options;
  toSel.innerHTML = options;
  fromSel.value = byCode[start] ? start : "ENTRY";
  toSel.value = byCode[target] ? target : "204";

  function buildRoute() {
    const a = byCode[fromSel.value], b = byCode[toSel.value];
    if (!a || !b) return;
    if (a.code === b.code) { U.toast("Бастапқы және соңғы нүкте бірдей", "warning"); return; }
    route = computeRoute(a, b);
    selected = null;
    const mins = Math.floor(route.seconds / 60), secs = route.seconds % 60;
    document.getElementById("routeInfo").innerHTML = `
      <div class="d-flex gap-2 mb-3"><span class="chip"><i class="bi bi-rulers"></i>~${route.meters} м</span>
      <span class="chip"><i class="bi bi-stopwatch"></i>~${mins ? mins + " мин " : ""}${secs} с</span>
      <span class="chip"><i class="bi bi-layers"></i>${a.floor}→${b.floor} қабат</span></div>
      <ol class="route-steps">${route.steps.map((s) => `<li>${U.escape(s)}</li>`).join("")}</ol>
      ${a.floor !== b.floor ? `<button class="btn-u sm ghost mt-2" id="showDest"><i class="bi bi-layers"></i>${b.floor}-қабатты көрсету</button>` : ""}`;
    const sd = document.getElementById("showDest");
    if (sd) sd.onclick = () => setFloor(b.floor);
    setFloor(a.floor);
    if (a.floor !== b.floor) setTimeout(() => { if (route && route.b === b) setFloor(b.floor); }, 2600);
  }

  document.getElementById("routeForm").addEventListener("submit", (e) => { e.preventDefault(); buildRoute(); });
  document.getElementById("swapBtn").addEventListener("click", () => { [fromSel.value, toSel.value] = [toSel.value, fromSel.value]; buildRoute(); });
  document.querySelectorAll("#floorTabs button").forEach((b) => b.addEventListener("click", () => setFloor(+b.dataset.floor)));

  draw();
  if (target && byCode[target]) buildRoute();
});
