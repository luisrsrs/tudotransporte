/* Tudo Transporte — simulador de letreiro de ônibus */
{
const { norm, layer, Panel } = window.LED;
const $ = id => document.getElementById(id);
const blank = () => ({ l1: '', l2: '', eff: 'fixo', sec: 3 });
const SAMPLE = {
  top: [{ l1: 'TERMINAL', l2: 'CENTRAL', eff: 'fixo', sec: 4 }, { l1: 'BOA VIAGEM', l2: '', eff: 'piscar', sec: 3 }],
  aux: [{ l1: '101', l2: '', eff: 'fixo', sec: 3 }, { l1: 'VIA', l2: 'CENTRO', eff: 'subir', sec: 3 }, { l1: 'PISO', l2: 'BAIXO', eff: 'fixo', sec: 2 }, { l1: 'ACESSIVEL', l2: '', eff: 'rolar', sec: 3 }],
  bigTop: true, bigAux: true, color: '#f6f1e3', speed: 36,
  empresa: 'Viação Exemplo', prefixo: '10-101', placa: 'BRA2E26', tarifa: 'R$ 5,00', body: '#c8202b'
};
const clone = o => JSON.parse(JSON.stringify(o));
function valid(o) { return o && Array.isArray(o.top) && o.top.length === 2 && Array.isArray(o.aux) && o.aux.length === 4; }
function sanitize(o) {
  const S = clone(SAMPLE);
  ['top', 'aux'].forEach(k => o[k].forEach((m, i) => { S[k][i] = { l1: String(m.l1 || '').slice(0, 40), l2: String(m.l2 || '').slice(0, 30), eff: ['fixo', 'rolar', 'piscar', 'subir'].includes(m.eff) ? m.eff : 'fixo', sec: Math.min(30, Math.max(1, +m.sec || 3)) }; }));
  ['empresa', 'prefixo', 'placa', 'tarifa'].forEach(k => { if (typeof o[k] === 'string') S[k] = o[k].slice(0, 20); });
  ['color', 'body'].forEach(k => { if (/^#[0-9a-f]{6}$/i.test(o[k])) S[k] = o[k]; });
  if (+o.speed >= 10 && +o.speed <= 80) S.speed = +o.speed;
  S.bigTop = o.bigTop !== false; S.bigAux = o.bigAux !== false;
  return S;
}
let S = null;
try {
  const c = new URLSearchParams(location.search).get('c');
  if (c) { const o = JSON.parse(decodeURIComponent(escape(atob(c)))); if (valid(o)) S = sanitize(o); }
} catch (e) {}
if (!S) try { const o = JSON.parse(localStorage.getItem('tudotransporte-letreiro')); if (valid(o)) S = sanitize(o); } catch (e) {}
if (!S) S = clone(SAMPLE);
const save = () => { try { localStorage.setItem('tudotransporte-letreiro', JSON.stringify(S)); } catch (e) {} };

const EFF = [['fixo', 'Fixo'], ['rolar', 'Rolagem'], ['piscar', 'Piscar'], ['subir', 'Subir']];
function rowsHTML(k, n) {
  return Array.from({ length: n }, (_, i) => `<div class="row" id="r-${k}-${i}"><span class="num">${i + 1}</span><input type="text" data-s="${k}" data-i="${i}" data-k="l1" aria-label="Mensagem ${i + 1} linha 1" maxlength="40"><input class="l2" type="text" data-s="${k}" data-i="${i}" data-k="l2" aria-label="Mensagem ${i + 1} linha 2" maxlength="30" placeholder="Linha 2"><select data-s="${k}" data-i="${i}" data-k="eff" aria-label="Efeito ${i + 1}">${EFF.map(e => `<option value="${e[0]}">${e[1]}</option>`).join('')}</select><input class="sec" type="number" min="1" max="30" data-s="${k}" data-i="${i}" data-k="sec" aria-label="Segundos ${i + 1}"></div>`).join('');
}
$('rows-top').innerHTML = rowsHTML('top', 2);
$('rows-aux').innerHTML = rowsHTML('aux', 4);
const OPTS = ['color', 'empresa', 'prefixo', 'placa', 'tarifa', 'body'];
function fill() {
  document.querySelectorAll('[data-s]').forEach(el => { el.value = S[el.dataset.s][el.dataset.i][el.dataset.k]; });
  $('bigTop').checked = S.bigTop; $('bigAux').checked = S.bigAux;
  OPTS.forEach(k => $(k).value = S[k]); $('speed').value = 90 - S.speed; deco();
}
function deco() {
  $('bus').style.setProperty('--body', S.body);
  $('co').textContent = S.empresa; $('pfx').textContent = S.prefixo; $('fare').textContent = S.tarifa;
  $('fare').style.display = S.tarifa.trim() ? '' : 'none';
  $('plate').textContent = norm(S.placa).replace(/[^A-Z0-9]/g, '');
}

/* Sequenciador (usado na tela e na exportação do GIF) */
function seq(key, panel) { return { key, panel, idx: 0, start: 0, cache: new Map() }; }
const big = s => s.key === 'top' ? S.bigTop : S.bigAux;
const active = s => S[s.key].map((m, i) => ({ m, i })).filter(o => (o.m.l1 + o.m.l2).trim());
function lay(s, m) { const k = m.l1 + '\n' + m.l2 + big(s); let L = s.cache.get(k); if (!L) { L = layer(m, big(s)); s.cache.set(k, L); } return L; }
const effOf = (s, m, L) => L.w > s.panel.cols && m.eff !== 'rolar' ? 'rolar' : m.eff;
const durOf = (s, m, L) => { const b = Math.max(1, +m.sec || 3) * 1000; return effOf(s, m, L) === 'rolar' ? Math.max(b, (s.panel.cols + L.w) * S.speed + 200) : b; };
function step(s, now) {
  const P = s.panel, list = active(s); P.clear(); let cur = null;
  if (list.length) {
    let pos = list.findIndex(o => o.i >= s.idx); if (pos < 0) pos = 0;
    cur = list[pos]; s.idx = cur.i;
    let L = lay(s, cur.m);
    if (now - s.start > durOf(s, cur.m, L)) { pos = (pos + 1) % list.length; cur = list[pos]; s.idx = cur.i; s.start = now; L = lay(s, cur.m); }
    const t = now - s.start, e = effOf(s, cur.m, L);
    let ox = (P.cols - L.w) >> 1, oy = (P.rows - L.h) >> 1, show = true;
    if (e === 'rolar') ox = P.cols - Math.floor(t / S.speed);
    if (e === 'subir') oy += Math.max(0, P.rows - Math.floor(t / 45));
    if (e === 'piscar') show = t % 900 < 560;
    if (show) P.blit(L, ox, oy);
  }
  return cur;
}
const cycle = s => { const l = active(s); return l.reduce((a, o) => a + durOf(s, o.m, lay(s, o.m)), 0); };

const pTop = Panel($('cTop'), 128, 16, { color: S.color }), pAux = Panel($('cAux'), 64, 16, { color: S.color });
const signs = [seq('top', pTop), seq('aux', pAux)];
let running = true, pausedAt = 0, last = 0, lastStatus = '';
function loop(now) {
  requestAnimationFrame(loop);
  if (!running || now - last < 30) return; last = now;
  const txt = signs.map(s => {
    const cur = step(s, now); s.panel.paint();
    document.querySelectorAll(`[id^="r-${s.key}-"]`).forEach((r, i) => r.classList.toggle('on', !!cur && cur.i === i));
    return cur ? norm((cur.m.l1 + ' ' + cur.m.l2).trim()) : '—';
  });
  const st = `Superior: ${txt[0]}  ·  Auxiliar: ${txt[1]}`;
  if (st !== lastStatus) { lastStatus = st; $('status').textContent = st; }
}

$('f').addEventListener('input', e => {
  const el = e.target, d = el.dataset;
  if (d.s) {
    S[d.s][d.i][d.k] = d.k === 'sec' ? (+el.value || 3) : el.value;
    if (d.k !== 'sec') { const s = signs.find(x => x.key === d.s); s.idx = +d.i; s.start = performance.now(); }
  } else if (el.id === 'bigTop' || el.id === 'bigAux') { S[el.id] = el.checked; signs.forEach(s => s.cache.clear()); }
  else if (el.id === 'speed') S.speed = 90 - (+el.value);
  else if (OPTS.includes(el.id)) { S[el.id] = el.value; if (el.id === 'color') signs.forEach(s => s.panel.color(S.color)); deco(); }
  save();
});
$('f').addEventListener('submit', e => e.preventDefault());
$('play').onclick = () => { const now = performance.now(); if (running) pausedAt = now; else signs.forEach(s => s.start += now - pausedAt); running = !running; $('play').textContent = running ? 'Pausar' : 'Continuar'; };
$('restart').onclick = () => { const now = performance.now(); signs.forEach(s => { s.idx = 0; s.start = now; }); };
$('sample').onclick = () => { S = clone(SAMPLE); signs.forEach(s => { s.cache.clear(); s.idx = 0; s.start = performance.now(); s.panel.color(S.color); }); fill(); save(); };
$('clear').onclick = () => { S.top = S.top.map(blank); S.aux = S.aux.map(blank); fill(); save(); };

const msg = t => { $('msg').textContent = t; clearTimeout(msg.t); msg.t = setTimeout(() => $('msg').textContent = '', 5000); };
$('share').onclick = async () => {
  const url = location.origin + location.pathname + '?c=' + btoa(unescape(encodeURIComponent(JSON.stringify(S))));
  try { await navigator.clipboard.writeText(url); msg('Link copiado! Quem abrir verá o seu letreiro.'); }
  catch (e) { $('shareOut').hidden = false; $('shareOut').value = url; $('shareOut').select(); msg('Copie o link no campo abaixo.'); }
};

/* Exportação em GIF animado (codificador próprio, 4 cores) */
function vpanel(cols, rows) {
  const grid = new Uint8Array(cols * rows);
  return { cols, rows, grid, clear() { grid.fill(0); },
    blit(L, ox, oy) { for (let y = 0; y < L.h; y++) { const gy = y + oy; if (gy < 0 || gy >= rows) continue; for (let x = 0; x < L.w; x++) { const gx = x + ox; if (gx >= 0 && gx < cols && L.d[y * L.w + x]) grid[gy * cols + gx] = 1; } } } };
}
function lzw(min, px) {
  const clear = 1 << min, eoi = clear + 1, out = [];
  let size = min + 1, next = eoi + 1, dict = new Map(), buf = 0, nb = 0;
  const emit = c => { buf |= c << nb; nb += size; while (nb >= 8) { out.push(buf & 255); buf >>= 8; nb -= 8; } };
  emit(clear);
  let prefix = px[0];
  for (let i = 1; i < px.length; i++) {
    const k = px[i], key = prefix << 8 | k, hit = dict.get(key);
    if (hit !== undefined) { prefix = hit; continue; }
    emit(prefix);
    if (next === 4096) { emit(clear); dict = new Map(); size = min + 1; next = eoi + 1; }
    else { if (next >= (1 << size)) size++; dict.set(key, next++); }
    prefix = k;
  }
  emit(prefix); emit(eoi);
  if (nb > 0) out.push(buf & 255);
  return out;
}
function gif(w, h, pal, frames) {
  const b = [], w16 = v => b.push(v & 255, v >> 8 & 255);
  b.push(...[...'GIF89a'].map(c => c.charCodeAt(0))); w16(w); w16(h); b.push(0xF1, 0, 0);
  pal.forEach(c => b.push(c[0], c[1], c[2]));
  b.push(0x21, 0xFF, 0x0B, ...[...'NETSCAPE2.0'].map(c => c.charCodeAt(0)), 3, 1, 0, 0, 0);
  frames.forEach(f => {
    b.push(0x21, 0xF9, 4, 0); w16(f.delay); b.push(0, 0);
    b.push(0x2C); w16(0); w16(0); w16(w); w16(h); b.push(0, 2);
    const data = lzw(2, f.px);
    for (let i = 0; i < data.length; i += 255) { const part = data.slice(i, i + 255); b.push(part.length, ...part); }
    b.push(0);
  });
  b.push(0x3B);
  return new Uint8Array(b);
}
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
$('gif').onclick = () => {
  $('gif').disabled = true; msg('Gerando GIF…');
  setTimeout(() => {
    try {
      const D = 4, pad = 8, vt = vpanel(128, 16), va = vpanel(64, 16);
      const st = [seq('top', vt), seq('aux', va)];
      const W = 128 * D + pad * 2, H = 16 * D * 2 + pad * 3;
      const on = hex(S.color), pal = [[0, 0, 0], [38, 38, 38], on, on.map(v => v * .45 | 0)];
      const total = Math.min(30000, Math.max(2000, ...st.map(cycle))), frames = [];
      let prev = '';
      for (let t = 0; t < total; t += 100) {
        st.forEach(s => step(s, t));
        const px = new Uint8Array(W * H);
        [[vt, pad], [va, pad * 2 + 16 * D]].forEach(([p, y0]) => {
          for (let i = 0; i < p.grid.length; i++) {
            const gx = pad + (i % p.cols) * D, gy = y0 + Math.floor(i / p.cols) * D, lit = p.grid[i];
            for (let y = 0; y < 3; y++) for (let x = 0; x < 3; x++) {
              const corner = (x !== 1 && y !== 1);
              px[(gy + y) * W + gx + x] = lit ? (corner ? 3 : 2) : (corner ? 0 : 1);
            }
          }
        });
        const key = vt.grid.join('') + va.grid.join('');
        if (key === prev) frames[frames.length - 1].delay += 10;
        else { frames.push({ px, delay: 10 }); prev = key; }
      }
      const blob = new Blob([gif(W, H, pal, frames)], { type: 'image/gif' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = 'letreiro-tudotransporte.gif';
      document.body.appendChild(a); a.click(); a.remove();
      msg(`GIF pronto (${Math.round(blob.size / 1024)} KB). Se o download não começar, abra o site no navegador.`);
    } catch (e) { msg('Não foi possível gerar o GIF neste navegador.'); }
    $('gif').disabled = false;
  }, 30);
};
window.__tudotransporteGif = { gif, lzw };

fill(); requestAnimationFrame(loop);
}
