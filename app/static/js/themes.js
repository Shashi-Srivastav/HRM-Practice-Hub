(() => {
  const picker = document.getElementById('theme-menu');
  const toggle = document.getElementById('theme-toggle');
  const canvas = document.getElementById('season');
  const hint = document.getElementById('season-hint');
  const c = canvas.getContext('2d');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W, H, theme, choice, bits = [], pile = [], balls = [], t = 0;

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
    hint.hidden = theme !== 'christmas' || !!closed;
    clearTimeout(timer);
    if (!hint.hidden) timer = setTimeout(() => hint.hidden = true, 6000);
  }
  document.getElementById('hint-close')?.addEventListener('click', () => {
    try { sessionStorage.setItem('snowHint', '1'); } catch {}
    hint.hidden = true;
  });

  function start() {
    theme = choice === 'auto' ? auto() : choice;
    W = canvas.width = innerWidth; H = canvas.height = innerHeight;
    const count = { christmas: 60, winter: 28, summer: 14 }[theme] || 0;
    bits = Array.from({ length: Math.round(Math.min(count, W / 14)) }, () => make(true));
    pile = new Array(Math.ceil(W / 8) + 1).fill(0);
    balls = [];
    showHint();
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
      const i = Math.max(0, Math.min(pile.length - 1, Math.round(p.x / 8)));
      if (theme === 'christmas' && p.y > H - pile[i]) {
        if (pile[i] < 28) for (let d = -2; d <= 2; d++) if (pile[i + d] !== undefined) pile[i + d] += (3 - Math.abs(d)) * .3;
        Object.assign(p, make(false));
      }
      if (p.y < -25 || p.y > H + 20) Object.assign(p, make(false), theme === 'summer' ? { y: H } : {});
      if (theme === 'christmas') circle(p.x, p.y, p.r, '#fff', '#9db8e0');
      else if (theme === 'winter') crystal(p);
      else circle(p.x, p.y, p.r, 'rgba(255,170,40,.35)');
    }
    if (theme === 'christmas') {
      c.beginPath(); c.moveTo(0, H);
      pile.forEach((h, i) => c.lineTo(i * 8, H - h));
      c.lineTo(W, H); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#9db8e0'; c.stroke();
      for (const b of balls) circle(b.x, H - b.r, b.r, '#fff', '#8fb0d8');
    }
    if (theme === 'summer') summer();
    requestAnimationFrame(draw);
  }

  // Sweep the mouse along the bottom to roll the fallen snow into a ball.
  addEventListener('pointermove', e => {
    if (theme !== 'christmas' || e.clientY < H - 60) return;
    let ball = balls.find(b => Math.abs(b.x - e.clientX) < b.r + 30);
    let got = 0;
    const mid = Math.round(e.clientX / 8);
    for (let i = mid - 3; i <= mid + 3; i++) if (pile[i] > 0) { got += pile[i]; pile[i] = 0; }
    if (!ball && got > 2) balls.push(ball = { x: e.clientX, r: 4 });
    if (ball) { ball.x = e.clientX; ball.r = Math.min(45, Math.sqrt(ball.r * ball.r + got * 2)); }
  });
  addEventListener('dblclick', e => {
    balls = balls.filter(b => Math.hypot(e.clientX - b.x, e.clientY - (H - b.r)) > b.r + 4);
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
  addEventListener('resize', start);
  const saved = read();
  choose(['auto', 'christmas', 'winter', 'summer', 'off'].includes(saved) ? saved : 'auto');
  draw();
})();
