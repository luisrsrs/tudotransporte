/* Mapas geográficos do Tudo Transporte: linhas e estações reais (OpenStreetMap) sobre o mapa da região. */
(function () {
  const CORES = {
    sp: { "1": "#0455a1", "2": "#007e5e", "3": "#ee372f", "4": "#f2c500", "5": "#9b3894", "6": "#f68b1f", "7": "#ca016b", "8": "#97a098", "9": "#01a9a7", "10": "#049fc3", "11": "#f04e23", "12": "#083e89", "13": "#00b352", "15": "#868d91", "17": "#c9a227" },
    rio: { "1": "#f08a24", "2": "#2e9e4f", "4": "#f2c500" },
    bh: { "1": "#f08a24" },
  };
  const PAL = ["#d6332a", "#1f5fbf", "#7b3fa0", "#e06c1f", "#2a9d8f", "#c9a400", "#8bc34a", "#6fa8dc", "#b5179e", "#3d5a80"];

  function cor(cidade, p, i) {
    const c = (p.cor || "").trim();
    if (/^#?[0-9a-f]{6}$/i.test(c)) return c[0] === "#" ? c : "#" + c;
    if (/^[a-z]+$/i.test(c)) return c;
    const m = (p.ref || "").match(/\d+/);
    return (m && CORES[cidade] && CORES[cidade][m[0]]) || PAL[i % PAL.length];
  }

  function rotulo(p) {
    const r = (p.ref || "").trim();
    let n = (p.nome || r).split(":")[0].replace(/\s*\(.*\)\s*$/, "").replace(/^Metr[oô] ?Rio /i, "Metrô ").trim();
    return (r && !n.includes(r) ? r + " · " : "") + n;
  }

  async function iniciar(el) {
    const cidade = el.dataset.cidade;
    const map = L.map(el, { scrollWheelZoom: false, zoomSnap: 0.5 });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">colaboradores do OpenStreetMap</a>',
    }).addTo(map);
    map.on("focus", () => map.scrollWheelZoom.enable());
    const dados = await (await fetch(el.dataset.geo)).json();
    const estacoes = new Map();
    const leg = [];
    const grupo = L.featureGroup().addTo(map);
    dados.features.forEach((f, i) => {
      const p = f.properties, c = cor(cidade, p, i);
      const linhas = f.geometry.coordinates.map((l) => l.map(([x, y]) => [y, x]));
      L.polyline(linhas, { color: "#fff", weight: 8, opacity: 0.9 }).addTo(grupo);
      L.polyline(linhas, { color: c, weight: 5, opacity: 0.95 }).bindPopup("<b>" + rotulo(p) + "</b>" + (p.operador ? "<br>" + p.operador : "")).addTo(grupo);
      leg.push([rotulo(p), c, p.modo]);
      (p.estacoes || []).forEach((s) => {
        const k = s.nome;
        const e = estacoes.get(k) || { ...s, linhas: [] };
        e.linhas.push(rotulo(p));
        estacoes.set(k, e);
      });
    });
    estacoes.forEach((s) => {
      const conex = s.linhas.length > 1;
      L.circleMarker([s.lat, s.lon], { radius: conex ? 6 : 4, color: "#1c1d20", weight: 2, fillColor: "#fff", fillOpacity: 1 })
        .bindTooltip(s.nome, { permanent: true, direction: "right", offset: [6, 0], className: "est" + (conex ? " est-c" : "") })
        .bindPopup("<b>" + s.nome + "</b><br>" + s.linhas.join("<br>"))
        .addTo(grupo);
    });
    map.fitBounds(grupo.getBounds(), { padding: [10, 10] });
    const zoomCls = () => { el.dataset.z = map.getZoom() < 11 ? "s" : map.getZoom() < 13 ? "m" : "g"; };
    map.on("zoomend", zoomCls); zoomCls();
    const lg = L.control({ position: "topright" });
    lg.onAdd = () => {
      const d = L.DomUtil.create("div", "mapa-leg");
      const aberto = window.innerWidth > 760;
      d.innerHTML = `<button type="button" aria-expanded="${aberto}">Linhas (${leg.length})</button><div class="mapa-leg-l"${aberto ? "" : " hidden"}>` +
        leg.map(([n, c]) => `<span><i style="background:${c}"></i>${n}</span>`).join("") + "</div>";
      const bt = d.querySelector("button"), lst = d.querySelector(".mapa-leg-l");
      bt.onclick = () => { lst.hidden = !lst.hidden; bt.setAttribute("aria-expanded", !lst.hidden); };
      L.DomEvent.disableClickPropagation(d);
      L.DomEvent.disableScrollPropagation(d);
      return d;
    };
    lg.addTo(map);
  }

  document.querySelectorAll(".mapa-geo").forEach((el) => iniciar(el).catch((e) => { el.innerHTML = '<p class="mapa-erro">Não foi possível carregar o mapa agora.</p>'; console.error(e); }));
})();
