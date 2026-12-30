(() => {
  const picker = document.getElementById('theme-menu');
  const toggle = document.getElementById('theme-toggle');
  const canvas = document.getElementById('season');
  const hint = document.getElementById('season-hint');
  const c = canvas.getContext('2d');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const CELL = 6;
  let W, H, theme, choice, bits = [], pile = [], balls = [], spray = [], held = null, last = null, t = 0;

  const read = () => { try { return localStorage.getItem('season'); } catch { return null; } };
  const auto = () => {
    if (navigator.webdriver) return 'off'; // keeps automated test runs clean
    const m = new Date().getMonth();
    return m === 11 ? 'christmas' : m < 2 ? 'winter' : m >= 3 && m <= 5 ? 'summer' : 'off';
  };
  const rand = (a, b) => a + Math.random() * (b - a);
  const make = anywhere => ({ x: rand(0, W), y: anywhere ? rand(0, H) : -20, r: rand(1.5, 3), s: rand(.4, 1), a: rand(0, 6) });

  // Home page only: hides after 6 seconds; closing it silences it until the tab is closed.
  let timer;
  function showHint() {
    if (!hint) return;
    let closed;
    try { closed = sessionStorage.getItem('snowHint'); } catch {}
    hint.hidden = theme !== 'christmas' || location.pathname !== '/' || !!closed;
    clearTimeout(timer);
    if (!hint.hidden) timer = setTimeout(() => hint.hidden = true, 6000);
  }
  document.getElementById('hint-close')?.addEventListener('click', () => {
    try { sessionStorage.setItem('snowHint', '1'); } catch {}
    hint.hidden = true;
  });

  addEventListener('page:load', showHint);

  function start() {
    theme = choice === 'auto' ? auto() : choice;
    fit();
    const count = { christmas: 30, winter: 28, summer: 14 }[theme] || 0;
    bits = Array.from({ length: Math.round(Math.min(count, W / 10)) }, () => make(true));
    pile = new Array(Math.ceil(W / CELL) + 1).fill(0);
    balls = []; spray = []; held = null;
    showHint();
  }

  function fit() {
    W = canvas.width = innerWidth; H = canvas.height = innerHeight;
  }

  function resize() {
    fit();
    const columns = Math.ceil(W / CELL) + 1;
    pile = Array.from({ length: columns }, (_, i) => pile[Math.floor(i / columns * pile.length)] || 0);
    bits.forEach(p => p.x %= W);
    balls.forEach(b => { b.x = Math.min(b.x, W - b.r); b.y = Math.min(b.y, H - b.r); });
  }

  // ---- snow physics ----
  const index = x => Math.max(0, Math.min(pile.length - 1, Math.round(x / CELL)));
  const floor = x => H - pile[index(x)];
  const add = (x, amount) => { const i = index(x); pile[i] = Math.min(22, pile[i] + amount); };

  function settle() { // steep piles slide until they reach a natural slope
    for (let i = 0; i < pile.length - 1; i++) {
      const d = pile[i] - pile[i + 1];
      if (Math.abs(d) > 4) { const move = (Math.abs(d) - 4) * .25 * Math.sign(d); pile[i] -= move; pile[i + 1] += move; }
    }
  }

  function kick(x, y, vx, vy, amount) {
    for (let n = 0; n < amount && spray.length < 300; n++)
      spray.push({ x, y, vx: vx * rand(.2, .7) + rand(-2, 2), vy: vy * rand(.1, .4) - rand(1, 5), r: rand(1.5, 3.5) });
  }

  function physics() {
    settle();
    pile = pile.map(h => h < .3 ? h * .99 : h * .9998); // melts: half gone in about a minute
    balls.forEach(b => { if (b !== held) b.r *= .99985; });
    balls = balls.filter(b => b === held || b.r > 6);
    spray = spray.filter(p => {
      p.vy += .3; p.x += p.vx; p.y += p.vy; p.vx *= .99;
      if (p.y < floor(p.x)) return p.x > 0 && p.x < W;
      add(p.x, p.r * .35);
      return false;
    });
    for (const b of balls) {
      if (b === held) continue;
      b.vy += .45; b.x += b.vx; b.y += b.vy;
      if (b.x < b.r || b.x > W - b.r) { b.x = Math.max(b.r, Math.min(W - b.r, b.x)); b.vx *= -.7; }
      const ground = floor(b.x);
      if (b.y + b.r >= ground) {
        if (b.vy > 7) kick(b.x, ground - 4, b.vx, -b.vy, 14);
        b.y = ground - b.r; b.vy = Math.abs(b.vy) > 2 ? -b.vy * .35 : 0;
        b.vx = b.vx * .985 + (pile[index(b.x - 18)] - pile[index(b.x + 18)]) * .012; // roll downhill
        const i = index(b.x), take = Math.min(pile[i], Math.abs(b.vx) * .5);
        pile[i] -= take; b.r = Math.min(55, Math.sqrt(b.r * b.r + take * 2.5)); // grow while rolling
      }
      b.spin += b.vx / b.r;
    }
    for (let i = 0; i < balls.length; i++) for (let j = i + 1; j < balls.length; j++) {
      const a = balls[i], b = balls[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, gap = a.r + b.r - d;
      if (gap <= 0) continue;
      const nx = dx / d, ny = dy / d, ma = a.r * a.r, mb = b.r * b.r, share = mb / (ma + mb);
      a.x -= nx * gap * share; a.y -= ny * gap * share; b.x += nx * gap * (1 - share); b.y += ny * gap * (1 - share);
      const closing = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
      if (closing < 0) {
        const push = -1.5 * closing / (1 / ma + 1 / mb);
        a.vx -= push * nx / ma; a.vy -= push * ny / ma; b.vx += push * nx / mb; b.vy += push * ny / mb;
      }
    }
  }

  function snowball(b) {
    c.save(); c.translate(b.x, b.y);
    const shade = c.createRadialGradient(-b.r * .35, -b.r * .35, 1, 0, 0, b.r);
    shade.addColorStop(0, '#fff'); shade.addColorStop(1, '#c4d8f2');
    circle(0, 0, b.r, shade, '#8fb0d8');
    c.rotate(b.spin);
    for (const [x, y] of [[.5, .1], [-.3, .45], [-.15, -.55]]) circle(x * b.r, y * b.r, b.r * .08, '#b4cbea');
    c.restore();
  }

  function circle(x, y, r, fill, line) {
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = fill; c.fill();
    if (line) { c.strokeStyle = line; c.stroke(); }
  }

  // Six-armed stellar dendrite, the shape of a real star snow crystal.
  function crystal(p) {
    const R = p.r * 3.5;
    c.save(); c.translate(p.x, p.y); c.rotate(p.a);
    c.strokeStyle = 'rgba(70,160,220,.65)'; c.lineWidth = 1;
    for (let arm = 0; arm < 6; arm++) {
      c.rotate(Math.PI / 3);
      c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -R);
      for (const at of [.45, .72]) {
        const side = R * (1 - at) * .7;
        c.moveTo(-side, -R * at - side); c.lineTo(0, -R * at); c.lineTo(side, -R * at - side);
      }
      c.stroke();
    }
    c.restore();
  }

  function summer() {
    const x = W, y = (document.querySelector('nav')?.offsetHeight || 60) + 40;
    const glow = c.createRadialGradient(x, y, 20, x, y, 220);
    glow.addColorStop(0, 'rgba(255,183,3,.18)'); glow.addColorStop(1, 'rgba(255,140,0,0)');
    c.fillStyle = glow; c.fillRect(x - 220, y - 220, 220, 440);
    c.strokeStyle = 'rgba(255,183,3,.8)'; c.lineWidth = 3;
    for (let i = 0; i < 14; i++) {
      const a = i * Math.PI / 7 + (still ? 0 : t / 300);
      c.beginPath(); c.moveTo(x + Math.cos(a) * 42, y + Math.sin(a) * 42); c.lineTo(x + Math.cos(a) * 56, y + Math.sin(a) * 56); c.stroke();
    }
    c.lineWidth = 1; circle(x, y, 34, '#ffc83d'); // centred on the edge, so half is visible
  }

  function draw() {
    t += 1;
    c.clearRect(0, 0, W, H);
    for (const p of bits) {
      if (!still) {
        p.y += theme === 'summer' ? -p.s * .3 : p.s * .8;
        p.x += Math.sin(t / 60 + p.a) * .3; p.a += .004;
      }
      if (theme === 'christmas' && p.y > floor(p.x)) {
        if (pile[index(p.x)] < 14) for (let d = -2; d <= 2; d++) add(p.x + d * CELL, (3 - Math.abs(d)) * 1.1);
        Object.assign(p, make(false));
      }
      if (p.y < -25 || p.y > H + 20) Object.assign(p, make(false), theme === 'summer' ? { y: H } : {});
      if (theme === 'christmas') circle(p.x, p.y, p.r, '#fff', '#9db8e0');
      else if (theme === 'winter') crystal(p);
      else circle(p.x, p.y, p.r, 'rgba(255,170,40,.35)');
    }
    if (theme === 'christmas') {
      physics();
      c.beginPath(); c.moveTo(0, H);
      pile.forEach((h, i) => c.lineTo(i * CELL, H - h));
      c.lineTo(W, H);
      const snow = c.createLinearGradient(0, H - 70, 0, H);
      snow.addColorStop(0, '#fff'); snow.addColorStop(1, '#d6e6fa');
      c.fillStyle = snow; c.fill(); c.strokeStyle = '#9db8e0'; c.stroke();
      spray.forEach(p => circle(p.x, p.y, p.r, '#fff', '#9db8e0'));
      balls.forEach(snowball);
    }
    if (theme === 'summer') summer();
    requestAnimationFrame(draw);
  }

  // Move to kick snow, drag to scoop or grab a ball, release to throw, double-click to burst.
  const ballAt = e => balls.find(b => Math.hypot(e.clientX - b.x, e.clientY - b.y) < b.r + 6);
  const busyArea = e => e.target.closest('a,button,input,select,textarea,label,summary,table,dialog,nav,pre,[draggable],.box');

  addEventListener('pointermove', e => {
    if (theme !== 'christmas') return;
    const x = e.clientX, y = e.clientY, vx = last ? x - last.x : 0, vy = last ? y - last.y : 0;
    last = { x, y };
    if (held) {
      held.x = x; held.y = Math.min(y, H - held.r);
      held.vx = Math.max(-25, Math.min(25, vx)); held.vy = Math.max(-25, Math.min(25, vy));
      held.spin += vx / held.r;
      return;
    }
    const speed = Math.hypot(vx, vy), i = index(x);
    if (y > floor(x) - 8 && speed > 3 && pile[i] > 2) {
      const take = Math.min(pile[i], speed * .4);
      pile[i] -= take;
      kick(x, floor(x) - 4, vx, vy, Math.ceil(take / 2));
    }
    balls.forEach(b => { if (Math.hypot(x - b.x, y - b.y) < b.r) { b.vx += vx * .25; b.vy += vy * .15 - 1; } });
  });
  addEventListener('pointerdown', e => {
    if (theme !== 'christmas' || e.button || busyArea(e)) return;
    held = ballAt(e);
    if (!held && e.clientY > floor(e.clientX) - 30 && balls.length < 15) {
      const i = index(e.clientX);
      for (let d = -3; d <= 3; d++) if (pile[i + d]) pile[i + d] *= .4;
      balls.push(held = { x: e.clientX, y: e.clientY, r: 14, vx: 0, vy: 0, spin: 0 });
    }
    if (held) e.preventDefault();
    last = { x: e.clientX, y: e.clientY };
  });
  addEventListener('pointerup', () => held = null);
  addEventListener('pointercancel', () => held = null);
  addEventListener('dblclick', e => {
    const b = theme === 'christmas' && ballAt(e);
    if (!b) return;
    balls = balls.filter(x => x !== b);
    kick(b.x, b.y, 0, -8, Math.round(b.r * 2));
  });

  function choose(value) {
    choice = value;
    picker.querySelectorAll('button').forEach(b => {
      const on = b.dataset.value === value;
      b.setAttribute('aria-pressed', on);
      if (on) toggle.textContent = b.textContent + ' ▾';
    });
    start();
  }
  picker.addEventListener('click', e => {
    const value = e.target.dataset.value;
    if (!value) return;
    try { localStorage.setItem('season', value); } catch {}
    picker.parentElement.open = false;
    choose(value);
  });
  addEventListener('click', e => { if (!e.target.closest('.theme')) picker.parentElement.open = false; });
  addEventListener('resize', resize);
  const saved = read();
  choose(['auto', 'christmas', 'winter', 'summer', 'off'].includes(saved) ? saved : 'auto');
  draw();
})();
