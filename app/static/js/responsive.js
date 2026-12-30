// Phone menu, and column names for tables that turn into cards on small screens.
{
  const nav = document.querySelector('nav'), button = document.getElementById('nav-toggle');
  const set = open => {
    nav.classList.toggle('open', open);
    button.setAttribute('aria-expanded', open);
    button.textContent = open ? '✕' : '☰';
  };
  button.addEventListener('click', () => set(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  addEventListener('page:load', () => { set(false); label(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });

  function label() {
    document.querySelectorAll('.hub table').forEach(table => {
      const names = [...table.rows[0]?.cells || []].map(c => c.textContent.replace('↕', '').trim());
      [...table.rows].slice(1).forEach(row => [...row.cells].forEach((cell, i) => { if (cell.colSpan === 1) cell.dataset.label = names[i]; }));
    });
    document.querySelector('.hub aside a.on')?.scrollIntoView({ block: 'nearest', inline: 'center' });
  }
  label();
}
