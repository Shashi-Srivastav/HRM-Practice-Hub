{
  const $ = id => document.getElementById(id);
  $('play').addEventListener('click', async e => {
    const chip = e.target.closest('.chip');
    if (chip) {
      $('p-method').value = chip.dataset.m;
      $('p-path').value = chip.dataset.path;
      $('p-body').value = chip.dataset.body;
      return;
    }
    if (e.target.id !== 'p-send') return;
    const method = $('p-method').value, path = $('p-path').value.trim();
    if (!path.startsWith('/api/lab/')) return $('p-status').textContent = 'The path must start with /api/lab/';
    const headers = {};
    if ($('p-auth').checked) headers['X-API-Key'] = 'lab-key-123';
    const body = method === 'GET' || method === 'DELETE' ? undefined : $('p-body').value;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const start = performance.now();
    try {
      const res = await fetch(path, { method, headers, body });
      const text = await res.text();
      $('p-status').textContent = `${res.status} ${res.statusText} · ${Math.round(performance.now() - start)} ms`;
      try { $('p-response').textContent = text ? JSON.stringify(JSON.parse(text), null, 2) : '(empty body)'; }
      catch { $('p-response').textContent = text; }
      $('p-assert').textContent = `pm.test("Status is ${res.status}", () => pm.response.to.have.status(${res.status}));\npm.test("Fast enough", () => pm.expect(pm.response.responseTime).to.be.below(1000));`;
    } catch {
      $('p-status').textContent = 'The request did not reach the server.';
    }
  });
}
