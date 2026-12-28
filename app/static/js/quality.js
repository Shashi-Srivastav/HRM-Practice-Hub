{
const $ = id => document.getElementById(id);
const GOOD = '#22b573', BAD = '#ef4d67';
let csrf = '', last = '';
const safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tile = (value, label) => `<div class="kpi"><b>${value}</b><span>${label}</span></div>`;
const empty = '<p>No data yet.</p>';

const nice = max => { const step = Math.pow(10, Math.floor(Math.log10(max || 1))); return Math.max(4, Math.ceil(max / step) * step); };
function frame(max, xTitle, yTitle, body) {
  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const y = 250 - i * 57.5;
    grid += `<line class="grid" x1="60" x2="630" y1="${y}" y2="${y}"/><text class="tick" x="52" y="${y + 4}" text-anchor="end">${+(max * i / 4).toFixed(1)}</text>`;
  }
  return `<svg viewBox="0 0 640 310" class="chart" role="img" aria-label="${yTitle} by ${xTitle}">${grid}<line class="axis" x1="60" x2="60" y1="20" y2="250"/><line class="axis" x1="60" x2="630" y1="250" y2="250"/>${body}<text class="title" x="345" y="302">${xTitle}</text><text class="title" transform="translate(14 135) rotate(-90)">${yTitle}</text></svg>`;
}
function bars(items, xTitle, yTitle) { // items: [{label, tip, parts: [[value, color]]}]
  if (!items.length) return empty;
  const max = nice(Math.max(...items.map(i => i.parts.reduce((s, p) => s + p[0], 0)))), w = 570 / items.length, bw = Math.min(w * .65, 60);
  return frame(max, xTitle, yTitle, items.map((item, i) => {
    const x = 60 + i * w + (w - bw) / 2;
    let y = 250, out = `<g><title>${safe(item.tip)}</title>`;
    item.parts.forEach(([v, color]) => {
      const h = v / max * 230; y -= h;
      out += `<rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="3" fill="${color}"/>`;
    });
    if (items.length <= 12) out += `<text class="value" x="${x + bw / 2}" y="${y - 5}">${+item.parts.reduce((s, p) => s + p[0], 0).toFixed(1)}</text>`;
    if (items.length <= 10 || i % Math.ceil(items.length / 10) === 0) out += `<text class="tick" x="${x + bw / 2}" y="268" text-anchor="middle">${safe(item.label)}</text>`;
    return out + '</g>';
  }).join(''));
}
const legend = '<div class="legend"><span style="--c:#22b573">Passed</span><span style="--c:#ef4d67">Failed</span></div>';
const stack = (label, p, f, extra = '') => ({ label, parts: [[p, GOOD], [f, BAD]], tip: `${extra || label}: ${p} passed, ${f} failed` });
function line(points, median, p95) {
  if (points.length < 2) return empty;
  const max = nice(Math.max(...points.map(p => p.ms))), X = i => 60 + i / (points.length - 1) * 570, Y = v => 250 - v / max * 230;
  const ticks = [0, .25, .5, .75, 1].map(q => { const i = Math.round(q * (points.length - 1)); return `<text class="tick" x="${X(i)}" y="268" text-anchor="middle">${i + 1}</text>`; }).join('');
  const ref = (v, color, name) => `<line x1="60" x2="630" y1="${Y(v)}" y2="${Y(v)}" stroke="${color}" stroke-dasharray="6 4"/><text class="value" x="590" y="${Y(v) - 5}">${name}</text>`;
  const dots = points.map((p, i) => `<circle cx="${X(i)}" cy="${Y(p.ms)}" r="3" fill="${p.ok ? '#7c72ff' : BAD}"><title>Request ${i + 1}: ${p.ms} ms</title></circle>`).join('');
  return frame(max, 'Request number', 'Milliseconds', `<polyline points="${points.map((p, i) => `${X(i)},${Y(p.ms)}`).join(' ')}" fill="none" stroke="#7c72ff" stroke-width="1.5"/>${dots}${ref(median, GOOD, 'median')}${ref(p95, '#f59e0b', 'p95')}${ticks}`);
}
const area = f => f.replace('test_', '').replace('_', ' ');
const note = (id, text) => $(`${id}-note`).textContent = text;

function render(d) {
  $('source').textContent = d.running ? `Running ${d.running} tests…` : d.source;
  const latest = {};
  d.history.forEach(r => latest[r.section] = r);
  const sum = key => Object.values(latest).reduce((s, r) => s + r[key], 0);
  const groups = {};
  d.ui.forEach(r => { const g = groups[area(r.file)] ||= [0, 0]; g[r.status === 'passed' ? 0 : 1]++; });
  const uiFail = d.ui.filter(r => r.status !== 'passed'), real = uiFail.filter(r => !r.planted && !r.file.includes('planted')).length;
  $('kpis').innerHTML = tile(d.ui.length, 'UI tests in the latest run') + tile(uiFail.length, 'UI failures') + tile(sum('passed') + sum('failed'), 'API tests, latest runs') + tile(sum('failed'), 'API failures');
  $('ui').innerHTML = legend + bars(Object.entries(groups).map(([k, [p, f]]) => stack(k, p, f)), 'Test area', 'Tests');
  note('ui', d.ui.length ? `Right now: ${uiFail.length} of ${d.ui.length} failed. ${real} of those are outside the planted bugs.` : '');
  $('api').innerHTML = legend + bars(Object.entries(latest).map(([k, r]) => stack(area(k), r.passed, r.failed)), 'API section', 'Tests');
  note('api', Object.keys(latest).length ? `Right now: ${sum('passed')} passed and ${sum('failed')} failed across ${Object.keys(latest).length} sections.` : 'Press Run all on the API page to fill this.');
  $('history').innerHTML = legend + bars(d.history.map((r, i) => stack(`#${i + 1}`, r.passed, r.failed, `Run ${i + 1}, ${r.section}, ${r.at}`)), 'Run number', 'Tests');
  note('history', d.history.length ? 'Each bar is one section run. Hover a bar to see its section and time.' : '');

  const points = d.load.points, ms = points.map(p => p.ms).sort((a, b) => a - b);
  const at = q => ms.length ? ms[Math.min(ms.length - 1, Math.floor(ms.length * q))] : 0;
  const rps = d.load.seconds ? Math.round(points.length / d.load.seconds) : 0, errors = points.filter(p => !p.ok).length;
  $('load-kpis').innerHTML = tile(`${at(.5)} ms`, 'median') + tile(`${at(.95)} ms`, '95th percentile') + tile(rps, 'requests per second') + tile(errors, 'errors');
  $('line').innerHTML = line(points, at(.5), at(.95));
  note('line', ms.length ? `Right now: half answered within ${at(.5)} ms, 95% within ${at(.95)} ms, with ${errors} errors.` : 'Start a load test to fill this.');
  const max = ms.at(-1) || 0, buckets = Array(8).fill(0);
  ms.forEach(v => buckets[Math.min(7, Math.floor(v / (max || 1) * 8))]++);
  $('spread').innerHTML = ms.length ? bars(buckets.map((n, i) => ({ label: `${Math.round(max * i / 8)}–${Math.round(max * (i + 1) / 8)}`, parts: [[n, '#8b3ff0']], tip: `${n} requests` })), 'Response time (ms)', 'Requests') : empty;
  note('spread', ms.length ? `Right now: ${buckets[0]} of ${ms.length} requests fell in the fastest range.` : '');
  $('runs').innerHTML = bars(d.load_runs.map((r, i) => ({ label: `#${i + 1} (${r.users}u)`, parts: [[r.p95, '#0f8fd6']], tip: `${r.at}: ${r.users} users, ${r.requests} requests` })), 'Run (users)', 'p95 ms');
  note('runs', d.load_runs.length > 1 ? `Latest p95 is ${d.load_runs.at(-1).p95} ms, the run before was ${d.load_runs.at(-2).p95} ms. Small local tests vary, so compare several.` : 'Run two or more load tests to compare.');
  $('runs-table').innerHTML = d.load_runs.length ? '<table><tr><th>Run</th><th>When</th><th>Users</th><th>Requests</th><th>Median ms</th><th>p95 ms</th><th>Per second</th><th>Errors</th></tr>' + d.load_runs.map((r, i) => `<tr><td>#${i + 1}</td><td>${safe(r.at)}</td><td>${r.users}</td><td>${r.requests}</td><td>${r.p50}</td><td>${r.p95}</td><td>${r.rps}</td><td>${r.errors}</td></tr>`).join('') + '</table>' : '';
  const slow = [...d.ui].sort((a, b) => b.time - a.time).slice(0, 8);
  $('slow').innerHTML = bars(slow.map((r, i) => ({ label: `${i + 1}`, parts: [[r.time, '#d6459b']], tip: r.name })), 'Rank', 'Seconds');
  $('slow-names').innerHTML = slow.map(r => `<li><code>${safe(r.name)}</code> ${r.time} s</li>`).join('');
  note('slow', slow.length ? `Right now: the slowest is ${slow[0].name} at ${slow[0].time} s.` : '');
  if (d.load.running) $('load-note').textContent = `Running: ${points.length} of ${d.load.total}`;
  else if ($('load-note').textContent.startsWith('Running') || $('load-note').textContent === 'Starting…') $('load-note').textContent = 'Finished.';
  if ($('start')) $('start').disabled = d.load.running;
}

const root = $('dash');
async function refresh() {
  if (!root.isConnected) return; // left the dashboard
  try {
    const d = await (await fetch('/quality/data')).json();
    if (!root.isConnected) return;
    csrf = d.csrf;
    const now = JSON.stringify([d.history, d.load, d.load_runs, d.ui, d.running]);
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

}
