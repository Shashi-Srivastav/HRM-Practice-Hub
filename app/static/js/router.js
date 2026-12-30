// Moves between pages without reloading: fetch the next page and swap its content.
{
  const main = document.querySelector('main');
  const loaded = new Set([...document.scripts].map(s => s.src).filter(src => src && !src.startsWith(location.origin)));
  const skip = ['/static', '/docs', '/redoc', '/framework/report', '/api-testing/report', '/quality/report'];
  let turn = 0;

  async function runScripts() {
    for (const old of main.querySelectorAll('script')) {
      if (loaded.has(old.src)) continue;
      const script = document.createElement('script');
      await new Promise(done => {
        if (old.src) {
          script.src = old.src;
          script.onload = () => { if (!old.src.startsWith(location.origin)) loaded.add(old.src); done(); };
          script.onerror = done;
          old.replaceWith(script);
        } else {
          script.textContent = old.textContent;
          old.replaceWith(script);
          done();
        }
      });
    }
  }

  async function visit(url, options = {}, push = true) {
    const mine = ++turn, from = location.pathname;
    document.body.classList.add('loading');
    try {
      const response = await fetch(url, options);
      if (!(response.headers.get('content-type') || '').includes('text/html')) return location.assign(url);
      const next = new DOMParser().parseFromString(await response.text(), 'text/html');
      if (mine !== turn) return;
      const target = new URL(response.url);
      target.hash = new URL(url, location.href).hash;
      if (push) history[target.pathname === from ? 'replaceState' : 'pushState']({}, '', target);
      document.querySelectorAll('nav > a').forEach(a => a.remove());
      const theme = document.querySelector('nav .theme');
      next.querySelectorAll('nav > a').forEach(a => theme.before(a));
      document.querySelector('footer').innerHTML = next.querySelector('footer').innerHTML;
      document.title = next.title;
      main.style.visibility = 'hidden'; // until the page's own scripts are ready
      main.innerHTML = next.querySelector('main').innerHTML;
      await runScripts();
      main.style.visibility = '';
      const stay = target.pathname === from || (from.startsWith('/automation') && target.pathname.startsWith('/automation'));
      if (target.hash) document.querySelector(target.hash)?.scrollIntoView();
      else if (!stay) scrollTo(0, 0);
      dispatchEvent(new Event('page:load'));
    } catch {
      location.assign(url);
    } finally {
      main.style.visibility = '';
      document.body.classList.remove('loading');
    }
  }

  const internal = url => url.origin === location.origin && !skip.some(p => url.pathname.startsWith(p));

  document.addEventListener('click', e => {
    const link = e.target.closest('a[href]');
    if (!link || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || link.target || link.hasAttribute('download')) return;
    const url = new URL(link.href);
    if (!internal(url) || link.getAttribute('href').startsWith('#')) return;
    e.preventDefault();
    visit(url.href);
  });

  document.addEventListener('submit', e => {
    if (e.defaultPrevented) return; // cancelled confirm, or handled by the page
    const form = e.target, url = new URL(form.getAttribute('action') || location.href, location.href);
    if (!internal(url) || form.method === 'dialog') return;
    e.preventDefault();
    const data = new URLSearchParams(new FormData(form));
    if (form.method === 'post') visit(url.href, { method: 'POST', body: data });
    else { url.search = data; visit(url.href); }
  });

  addEventListener('popstate', () => visit(location.href, {}, false));
}
