/* AI Assistant чат интерфейсі: /api/assistant эндпоинтімен жұмыс істейді */
document.addEventListener("DOMContentLoaded", () => {
  const U = window.UNIMAP;
  const log = document.getElementById("chatLog");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const suggest = document.getElementById("suggest");

  function add(html, who) {
    const div = document.createElement("div");
    div.className = "msg " + who;
    div.innerHTML = html;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
    return div;
  }

  function renderSuggestions(list) {
    if (!list || !list.length) return;
    suggest.innerHTML = list.map((s) => `<button type="button">${U.escape(s)}</button>`).join("");
  }

  async function ask(text) {
    text = text.trim();
    if (!text) return;
    add(U.escape(text), "me");
    input.value = "";
    const typing = add('<span class="typing"><span></span><span></span><span></span></span>', "bot");
    try {
      const [res] = await Promise.all([U.api("/api/assistant", { json: { message: text } }), new Promise((r) => setTimeout(r, 450))]);
      let html = U.escape(res.text);
      if (res.list && res.list.length) html += "<ul>" + res.list.map((l) => `<li>${U.escape(l)}</li>`).join("") + "</ul>";
      if (res.link) html += `<a class="msg-link" href="${U.escape(res.link.href)}"><i class="bi bi-arrow-right-circle"></i>${U.escape(res.link.label)}</a>`;
      typing.innerHTML = html;
      renderSuggestions(res.suggestions);
    } catch (e) {
      typing.innerHTML = "Сервермен байланыс болмады. Қайта көріңіз.";
    }
    log.scrollTop = log.scrollHeight;
  }

  form.addEventListener("submit", (e) => { e.preventDefault(); ask(input.value); });
  suggest.addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") ask(e.target.textContent); });
  input.focus();
});
