(() => {
  const picker = document.getElementById('theme');
  const canvas = document.getElementById('season');
  const hint = document.getElementById('season-hint');
  const c = canvas.getContext('2d');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W, H, theme, bits = [], pile = [], men = [], grow = null, t = 0;

  const read = () => { try { return localStorage.getItem('season'); } catch { return null; } };
  const auto = () => {
    if (navigator.webdriver) return 'off'; // keeps automated test runs clean
    const m = new Date().getMonth();
    return m === 11 ? 'christmas' : m < 2 ? 'winter' : m >= 3 && m <= 5 ? 'summer' : 'off';
  };
  const rand = (a, b) => a + Math.random() * (b - a);
  const make = anywhere => ({ x: rand(0, W), y: anywhere ? rand(0, H) : -10, r: rand(1.5, 4), s: rand(.5, 1.6), a: rand(0, 6) });
  const snowy = () => theme === 'christmas' || theme === 'winter';

  function start() {
    theme = picker.value === 'auto' ? auto() : picker.value;
    W = canvas.width = innerWidth; H = canvas.height = innerHeight;
    document.documentElement.dataset.season = theme;
    bits = theme === 'off' ? [] : Array.from({ length: Math.min(150, W / 8) }, () => make(true));
    pile = new Array(Math.ceil(W / 8) + 1).fill(0);
    men = []; grow = null;
    hint.hidden = !snowy();
  }

  function circle(x, y, r, fill, line) {
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = fill; c.fill();
    if (line) { c.strokeStyle = line; c.stroke(); }
  }

  function flake(p) {
    if (theme === 'christmas') return circle(p.x, p.y, p.r, '#fff', '#9db8e0');
    if (theme === 'summer') return circle(p.x, p.y, p.r, 'rgba(255,170,40,.45)');
    c.save(); c.translate(p.x, p.y); c.rotate(p.a); // ice shard
    c.beginPath(); c.moveTo(0, -p.r * 2.5); c.lineTo(p.r, 0); c.lineTo(0, p.r * 2.5); c.lineTo(-p.r, 0); c.closePath();
    c.fillStyle = 'rgba(150,215,255,.8)'; c.fill(); c.strokeStyle = '#4ba3d8'; c.stroke(); c.restore();
  }

  function snowman(m) {
    const ice = theme === 'winter' ? '#d6f1ff' : '#fff';
    let y = H - 20;
    m.parts.forEach((r, i) => {
      y -= r;
      circle(m.x, y, r, ice, '#8fb0d8');
      if (i === 2) {
        circle(m.x - r / 3, y - r / 4, 2, '#222'); circle(m.x + r / 3, y - r / 4, 2, '#222');
        c.fillStyle = '#f5821f'; c.beginPath(); c.moveTo(m.x, y); c.lineTo(m.x + r, y + 3); c.lineTo(m.x, y + 6); c.fill();
        c.fillStyle = '#c62f3b'; c.fillRect(m.x - r, y + r - 4, r * 2, 6);
      } else if (i === 1) { circle(m.x, y - 4, 2.5, '#333'); circle(m.x, y + 7, 2.5, '#333'); }
      y -= r * .75;
    });
  }

  function draw() {
    t += 1;
    c.clearRect(0, 0, W, H);
    for (const p of bits) {
      if (!still) {
        p.y += theme === 'summer' ? -p.s * .4 : p.s * (theme === 'winter' ? 2.2 : 1);
        p.x += Math.sin(t / 50 + p.a) * .5; p.a += .01;
      }
      const i = Math.max(0, Math.min(pile.length - 1, Math.round(p.x / 8)));
      if (snowy() && p.y > H - pile[i]) {
        if (pile[i] < 45) for (let d = -2; d <= 2; d++) if (pile[i + d] !== undefined) pile[i + d] += (3 - Math.abs(d)) * .25;
        Object.assign(p, make(false));
      }
      if (p.y < -20 || p.y > H + 10) Object.assign(p, make(false), theme === 'summer' ? { y: H } : {});
      flake(p);
    }
    if (snowy()) {
      c.beginPath(); c.moveTo(0, H);
      pile.forEach((h, i) => c.lineTo(i * 8, H - h));
      c.lineTo(W, H); c.fillStyle = theme === 'winter' ? 'rgba(180,225,255,.9)' : 'rgba(255,255,255,.95)'; c.fill();
      c.strokeStyle = '#9db8e0'; c.stroke();
    }
    if (theme === 'christmas') for (let x = 15, i = 0; x < W; x += 45, i++)
      circle(x, 4 + Math.sin(x / 60) * 3, 4, ['#e5383b', '#2a9d5c', '#f4b400', '#3a86ff'][(i + Math.floor(t / 30)) % 4]);
    if (theme === 'summer') {
      const x = W - 80, y = 130, glow = c.createRadialGradient(x, y, 20, x, y, 420);
      glow.addColorStop(0, 'rgba(255,183,3,.28)'); glow.addColorStop(1, 'rgba(255,140,0,0)');
      c.fillStyle = glow; c.fillRect(0, 0, W, H);
      c.strokeStyle = '#ffb703'; c.lineWidth = 4;
      for (let i = 0; i < 12; i++) {
        const a = i * Math.PI / 6 + (still ? 0 : t / 200);
        c.beginPath(); c.moveTo(x + Math.cos(a) * 38, y + Math.sin(a) * 38); c.lineTo(x + Math.cos(a) * 54, y + Math.sin(a) * 54); c.stroke();
      }
      c.lineWidth = 1; circle(x, y, 30, '#ffc83d');
    }
    men.forEach(snowman);
    if (grow) { grow.r = Math.min(34, grow.r + .5); circle(grow.x, grow.y, grow.r, '#fff', '#8fb0d8'); }
    requestAnimationFrame(draw);
  }

  // Hold the mouse on empty space to grow a snowball, then release to drop it.
  addEventListener('pointerdown', e => {
    if (!snowy() || e.button || e.target.closest('a,button,input,select,textarea,label,summary,table,dialog,nav,[draggable],.box')) return;
    e.preventDefault();
    grow = { x: e.clientX, y: e.clientY, r: 8 };
  });
  addEventListener('pointermove', e => { if (grow) { grow.x = e.clientX; grow.y = e.clientY; } });
  addEventListener('pointercancel', () => grow = null);
  addEventListener('pointerup', () => {
    if (!grow) return;
    const man = men.find(m => m.parts.length < 3 && Math.abs(m.x - grow.x) < 50);
    if (man) man.parts.push(Math.min(grow.r, man.parts.at(-1) * .75));
    else men.push({ x: grow.x, parts: [grow.r] });
    grow = null;
  });

  picker.value = read() || 'auto';
  picker.addEventListener('change', () => { try { localStorage.setItem('season', picker.value); } catch {} start(); });
  addEventListener('resize', start);
  start(); draw();
})();
