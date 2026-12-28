const $ = id => document.getElementById(id);
const GOOD = '#22b573', BAD = '#ef4d67';
let csrf = '', last = '';
const safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tile = (value, label) => `<div class="kpi"><b>${value}</b><span>${label}</span></div>`;
const empty = '<p>No data yet.</p>';

function donut(pass, fail) {
  if (!pass + fail && !pass) if (!fail) return empty;
  const pct = Math.round(pass / (pass + fail) * 100);
  return `<svg viewBox="0 0 42 42" class="donut" role="img" aria-label="${pct}% passed"><circle cx="21" cy="21" r="15.9" stroke="${BAD}"/><circle cx="21" cy="21" r="15.9" stroke="${GOOD}" stroke-dasharray="${pct} ${100 - pct}" transform="rotate(-90 21 21)"/><text x="21" y="23.5">${pct}%</text></svg><p class="center">${pass} passed, ${fail} failed</p>`;
}
function columns(items, height = 160) { // items: [{parts:[[value,color]], tip}]
  if (!items.length) return empty;
  const max = Math.max(...items.map(i => i.parts.reduce((s, p) => s + p[0], 0)), 1), w = 600 / Math.max(items.length, 12);
  return `<svg viewBox="0 0 600 ${height}" class="chart">` + items.map((item, i) => {
    let y = height;
    return `<g><title>${safe(item.tip)}</title>` + item.parts.map(([v, color]) => {
      const h = v / max * (height - 8); y -= h;
      return `<rect x="${i * w + 2}" y="${y}" width="${w - 4}" height="${h}" rx="3" fill="${color}"/>`;
    }).join('') + '</g>';
  }).join('') + '</svg>';
}
function line(points) {
  if (points.length < 2) return empty;
  const max = Math.max(...points.map(p => p.ms)), xy = points.map((p, i) => `${i / (points.length - 1) * 600},${150 - p.ms / max * 140}`).join(' ');
  return `<svg viewBox="0 0 600 150" class="chart"><defs><linearGradient id="fill" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#7c72ff" stop-opacity=".45"/><stop offset="1" stop-color="#7c72ff" stop-opacity="0"/></linearGradient></defs><polygon points="0,150 ${xy} 600,150" fill="url(#fill)"/><polyline points="${xy}" fill="none" stroke="#7c72ff" stroke-width="2.5"/></svg><p>Each point is one request, in order of completion. Peak ${max} ms.</p>`;
}

function render(d) {
  $('source').textContent = d.running ? `Running ${d.running} tests…` : d.source;
  const latest = {};
  d.history.forEach(r => latest[r.section] = r);
  const sum = key => Object.values(latest).reduce((s, r) => s + r[key], 0);
  const uiPass = d.ui.filter(r => r.status === 'passed').length;
  $('kpis').innerHTML = tile(d.ui.length, 'UI tests') + tile(sum('passed') + sum('failed'), 'API tests') + tile(d.history.length, 'API runs recorded') + tile(d.load.points.length, 'load requests');
  $('ui-donut').innerHTML = donut(uiPass, d.ui.length - uiPass);
  $('api-donut').innerHTML = donut(sum('passed'), sum('failed'));
  $('history').innerHTML = columns(d.history.map(r => ({ parts: [[r.passed, GOOD], [r.failed, BAD]], tip: `${r.at} ${r.section}: ${r.passed} passed, ${r.failed} failed` })));
  const points = d.load.points, ms = points.map(p => p.ms).sort((a, b) => a - b);
  const at = q => ms.length ? ms[Math.min(ms.length - 1, Math.floor(ms.length * q))] : 0;
  $('load-kpis').innerHTML = tile(at(.5), 'median ms') + tile(at(.95), '95th percentile ms') + tile(d.load.seconds ? Math.round(points.length / d.load.seconds) : 0, 'requests per second') + tile(points.filter(p => !p.ok).length, 'errors');
  $('line').innerHTML = line(points);
  const max = ms.at(-1) || 0, buckets = Array(12).fill(0);
  ms.forEach(v => buckets[Math.min(11, Math.floor(v / (max || 1) * 12))]++);
  $('spread').innerHTML = ms.length ? columns(buckets.map((n, i) => ({ parts: [[n, '#8b3ff0']], tip: `up to ${Math.round(max * (i + 1) / 12)} ms: ${n}` })), 100) : empty;
  const slow = [...d.ui].sort((a, b) => b.time - a.time).slice(0, 8);
  $('slow').innerHTML = slow.map(r => `<div class="hbar"><span>${safe(r.name)}</span><i style="width:${r.time / (slow[0].time || 1) * 100}%"></i><b>${r.time}</b></div>`).join('') || empty;
  if (d.load.running) $('load-note').textContent = `Running: ${points.length} of ${d.load.total}`;
  if ($('start')) $('start').disabled = d.load.running;
}

async function refresh() {
  try {
    const d = await (await fetch('/quality/data')).json();
    csrf = d.csrf;
    const now = JSON.stringify([d.history, d.load, d.ui, d.running]);
    if (now !== last) { last = now; render(d); }
    setTimeout(refresh, d.load.running ? 400 : 3000);
  } catch { setTimeout(refresh, 5000); }
}
$('start')?.addEventListener('click', async () => {
  const res = await fetch('/quality/load', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRF': csrf }, body: JSON.stringify({ users: +$('users').value, requests: +$('total').value }) });
  const body = await res.json();
  $('load-note').textContent = res.ok ? 'Starting…' : (typeof body.detail === 'string' ? body.detail : 'Users 1 to 20, requests 10 to 200.');
});
$('dl-html').addEventListener('click', async () => {
  const css = (await Promise.all(['app', 'quality'].map(n => fetch(`/static/css/${n}.css`).then(r => r.text())))).join('\n');
  const copy = $('dash').cloneNode(true);
  copy.querySelectorAll('.noexport').forEach(n => n.remove());
  const page = `<!doctype html><meta charset="utf-8"><title>Quality report</title><style>${css}</style><main><div id="dash">${copy.innerHTML}</div><p>Generated ${new Date().toLocaleString()}</p></main>`;
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([page], { type: 'text/html' }));
  link.download = 'quality-report.html';
  link.click();
  URL.revokeObjectURL(link.href);
});
refresh();
