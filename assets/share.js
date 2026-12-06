document.addEventListener("click", async (e) => {
  const b = e.target.closest(".sh-lk");
  if (!b) return;
  const url = b.dataset.url, title = b.dataset.title;
  const lbl = b.querySelector("span");
  try {
    if (navigator.share && matchMedia("(pointer:coarse)").matches) { await navigator.share({ title, url }); return; }
    await navigator.clipboard.writeText(url);
    lbl.textContent = "Link copiado!";
  } catch (_) {
    try { const t = document.createElement("textarea"); t.value = url; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); lbl.textContent = "Link copiado!"; } catch (__) {}
  }
  setTimeout(() => (lbl.textContent = "Copiar link"), 2500);
});
