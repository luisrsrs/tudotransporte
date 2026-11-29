/* Tudo Transporte — motor de letreiro LED (fonte 5x7, camadas e desenho em canvas) */
(function () {
  const FONT = {A:'01110 10001 10001 11111 10001 10001 10001',B:'11110 10001 10001 11110 10001 10001 11110',C:'01110 10001 10000 10000 10000 10001 01110',D:'11110 10001 10001 10001 10001 10001 11110',E:'11111 10000 10000 11110 10000 10000 11111',F:'11111 10000 10000 11110 10000 10000 10000',G:'01110 10001 10000 10111 10001 10001 01111',H:'10001 10001 10001 11111 10001 10001 10001',I:'111 010 010 010 010 010 111',J:'00111 00010 00010 00010 00010 10010 01100',K:'10001 10010 10100 11000 10100 10010 10001',L:'10000 10000 10000 10000 10000 10000 11111',M:'10001 11011 10101 10101 10001 10001 10001',N:'10001 10001 11001 10101 10011 10001 10001',O:'01110 10001 10001 10001 10001 10001 01110',P:'11110 10001 10001 11110 10000 10000 10000',Q:'01110 10001 10001 10001 10101 10010 01101',R:'11110 10001 10001 11110 10100 10010 10001',S:'01111 10000 10000 01110 00001 00001 11110',T:'11111 00100 00100 00100 00100 00100 00100',U:'10001 10001 10001 10001 10001 10001 01110',V:'10001 10001 10001 10001 10001 01010 00100',W:'10001 10001 10001 10101 10101 10101 01010',X:'10001 10001 01010 00100 01010 10001 10001',Y:'10001 10001 01010 00100 00100 00100 00100',Z:'11111 00001 00010 00100 01000 10000 11111',
    0:'01110 10001 10011 10101 11001 10001 01110',1:'010 110 010 010 010 010 111',2:'01110 10001 00001 00010 00100 01000 11111',3:'11111 00010 00100 00010 00001 10001 01110',4:'00010 00110 01010 10010 11111 00010 00010',5:'11111 10000 11110 00001 00001 10001 01110',6:'00110 01000 10000 11110 10001 10001 01110',7:'11111 00001 00010 00100 01000 01000 01000',8:'01110 10001 10001 01110 10001 10001 01110',9:'01110 10001 10001 01111 00001 00010 01100',
    '.':'0 0 0 0 0 0 1',',':'00 00 00 00 00 01 10',':':'0 0 1 0 0 1 0',';':'00 00 01 00 00 01 10','-':'000 000 000 111 000 000 000','/':'00001 00010 00010 00100 01000 01000 10000','(':'01 10 10 10 10 10 01',')':'10 01 01 01 01 01 10','!':'1 1 1 1 1 0 1','?':'01110 10001 00001 00010 00100 00000 00100',"'":'1 1 0 0 0 0 0','"':'101 101 000 000 000 000 000','+':'000 000 010 111 010 000 000','=':'000 000 111 000 111 000 000','&':'01100 10010 10100 01000 10101 10010 01101','$':'00100 01111 10100 01110 00101 11110 00100','%':'11001 11010 00010 00100 01000 01011 10011','º':'111 101 111 000 000 000 000','>':'1000 0100 0010 0001 0010 0100 1000','<':'0001 0010 0100 1000 0100 0010 0001','•':'000 000 011 011 000 000 000','#':'01010 11111 01010 01010 01010 11111 01010'};
  const G = {};
  for (const k in FONT) G[k] = FONT[k].split(' ');
  const norm = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/[ºª°]/g, 'º').replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/[–—]/g, '-');

  // Converte texto em colunas (bitmask de 7 linhas)
  function line(s) {
    const c = [];
    [...norm(s.trim())].forEach((ch, i) => {
      if (i) c.push(0);
      if (ch === ' ') { c.push(0, 0); return; }
      const g = G[ch] || G['?'];
      for (let x = 0; x < g[0].length; x++) {
        let m = 0;
        for (let y = 0; y < 7; y++) if (g[y][x] === '1') m |= 1 << y;
        c.push(m);
      }
    });
    return c;
  }

  // Camada de bits para uma mensagem (1 linha grande/normal ou 2 linhas)
  function layer(m, big) {
    let a = m.l1 || '', b = m.l2 || '';
    if (!a.trim()) { a = b; b = ''; }
    const A = line(a), B = line(b), two = !!b.trim(), s = two || !big ? 1 : 2;
    const w = two ? Math.max(A.length, B.length) : A.length * s, h = two ? 15 : 7 * s;
    const d = new Uint8Array(Math.max(w, 1) * h);
    const put = (L, x0, y0) => L.forEach((col, x) => {
      for (let y = 0; y < 7; y++) if (col >> y & 1)
        for (let i = 0; i < s; i++) for (let j = 0; j < s; j++) d[(y0 + y * s + j) * w + x0 + x * s + i] = 1;
    });
    if (two) { put(A, (w - A.length) >> 1, 0); put(B, (w - B.length) >> 1, 8); } else put(A, 0, 0);
    return { w, h, d };
  }

  // Painel LED desenhado em canvas
  function Panel(canvas, cols, rows, opt) {
    opt = opt || {};
    const P = opt.pitch || 8;
    canvas.width = cols * P; canvas.height = rows * P;
    const ctx = canvas.getContext('2d');
    const grid = new Uint8Array(cols * rows), prev = new Uint8Array(cols * rows).fill(2);
    let ON, OFF;
    function sprite(col, on) {
      const c = document.createElement('canvas'); c.width = c.height = P;
      const x = c.getContext('2d');
      x.fillStyle = opt.bg || '#070707'; x.fillRect(0, 0, P, P);
      if (on) {
        const g = x.createRadialGradient(P / 2, P / 2, 0, P / 2, P / 2, P / 2);
        g.addColorStop(0, '#fff'); g.addColorStop(.45, col); g.addColorStop(.75, col + '55'); g.addColorStop(1, '#0000');
        x.fillStyle = g; x.fillRect(0, 0, P, P);
      } else {
        x.fillStyle = opt.off || '#1e1e1e'; x.beginPath(); x.arc(P / 2, P / 2, P * .31, 0, 7); x.fill();
      }
      return c;
    }
    const api = {
      cols, rows, grid,
      color(col) { ON = sprite(col, 1); OFF = sprite(col, 0); prev.fill(2); },
      clear() { grid.fill(0); },
      blit(L, ox, oy) {
        for (let y = 0; y < L.h; y++) {
          const gy = y + oy; if (gy < 0 || gy >= rows) continue;
          for (let x = 0; x < L.w; x++) {
            const gx = x + ox;
            if (gx >= 0 && gx < cols && L.d[y * L.w + x]) grid[gy * cols + gx] = 1;
          }
        }
      },
      paint() {
        for (let i = 0; i < grid.length; i++) if (grid[i] !== prev[i]) {
          ctx.drawImage(grid[i] ? ON : OFF, (i % cols) * P, Math.floor(i / cols) * P);
          prev[i] = grid[i];
        }
      }
    };
    api.color(opt.color || '#f6f1e3');
    return api;
  }

  window.LED = { norm, line, layer, Panel };

  // Logo e faixa de manchetes (presentes em todas as páginas)
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('canvas[data-led-logo]').forEach(cv => {
    const L = layer({ l1: cv.dataset.ledLogo }, false);
    const p = Panel(cv, L.w + 2, 9, { pitch: 4, color: '#ffcf3a' });
    p.blit(L, 1, 1); p.paint();
  });
  const tk = document.querySelector('canvas[data-ticker]');
  if (tk) {
    const text = tk.dataset.ticker;
    const L = layer({ l1: text }, false);
    let panel, cols, t0 = performance.now();
    const setup = () => {
      cols = Math.max(40, Math.floor(tk.parentElement.clientWidth / 5));
      panel = Panel(tk, cols, 9, { pitch: 5, color: '#ffcf3a' });
    };
    setup();
    new ResizeObserver(setup).observe(tk.parentElement);
    const loop = now => {
      requestAnimationFrame(loop);
      const span = cols + L.w + 20;
      const x = reduce ? 1 : cols - Math.floor((now - t0) / 38) % span;
      panel.clear(); panel.blit(L, x, 1); panel.paint();
    };
    requestAnimationFrame(loop);
  }
})();
