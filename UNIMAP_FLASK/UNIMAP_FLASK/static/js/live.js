/* UNIMAP Live: сағат, санат бойынша сүзгі, жаңа жазбаларды 10 секунд сайын тексеру */
document.addEventListener("DOMContentLoaded", () => {
  const U = window.UNIMAP;
  const feed = document.getElementById("feed");
  const months = ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"];
  const days = ["жексенбі", "дүйсенбі", "сейсенбі", "сәрсенбі", "бейсенбі", "жұма", "сенбі"];
  let filter = "";

  function tick() {
    const d = new Date();
    document.getElementById("clock").textContent = d.toLocaleTimeString("ru-RU", { hour12: false });
    document.getElementById("dateNow").textContent = `${d.getDate()} ${months[d.getMonth()]}, ${days[d.getDay()]}`;
  }
  tick();
  setInterval(tick, 1000);

  function applyFilter() {
    feed.querySelectorAll(".post").forEach((p) => { p.style.display = !filter || p.dataset.cat === filter ? "" : "none"; });
  }
  document.querySelectorAll("#liveFilter a").forEach((a) => a.addEventListener("click", (e) => {
    e.preventDefault();
    filter = a.dataset.c;
    document.querySelectorAll("#liveFilter a").forEach((x) => x.classList.toggle("active", x === a));
    applyFilter();
  }));

  function maxId() {
    return Math.max(0, ...[...feed.querySelectorAll(".post")].map((p) => +p.dataset.id));
  }

  async function poll() {
    try {
      const data = await U.api("/api/live?after=" + maxId());
      data.posts.reverse().forEach((p) => {
        const art = document.createElement("article");
        art.className = "glass post new reveal in" + (p.pinned ? " pinned" : "");
        art.dataset.id = p.id;
        art.dataset.cat = p.category;
        art.innerHTML = `<div class="pico"><i class="bi ${U.escape(p.icon)}"></i></div><div class="flex-grow-1">
          <div class="d-flex flex-wrap gap-2 align-items-center mb-1"><span class="chip">${U.escape(p.category_label)}</span>
          <span class="chip" style="color:#67e8f9">ЖАҢА</span><span class="small muted ms-auto">${U.escape(p.created_at.replace("T", " "))}</span></div>
          <h6 class="mb-1">${U.escape(p.title)}</h6><p class="mb-0 muted small">${U.escape(p.body)}</p></div>`;
        feed.prepend(art);
        U.toast("UNIMAP Live: " + p.title, "info");
      });
      applyFilter();
      document.getElementById("lastSync").textContent = new Date().toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
    } catch (e) {
      document.getElementById("lastSync").textContent = "байланыс жоқ";
    }
  }
  poll();
  setInterval(poll, 10000);
});
