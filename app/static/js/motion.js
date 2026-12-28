// Scroll reveal and hover tilt. Switched off for automated browsers and reduced motion.
function motion() {
if (!navigator.webdriver && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const seen = new IntersectionObserver(list => list.forEach(e => e.isIntersecting && e.target.classList.add('in')), { threshold: .12 });
  document.querySelectorAll('.story').forEach(s => { s.classList.add('wait'); seen.observe(s); });
  const tilt = (area, target, degrees) => {
    area.addEventListener('pointermove', e => {
      const r = area.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      target.style.transform = `perspective(900px) rotateY(${x * degrees}deg) rotateX(${-y * degrees}deg)`;
    });
    area.addEventListener('pointerleave', () => target.style.transform = '');
  };
  document.querySelectorAll('.scene').forEach(s => tilt(s, s.firstElementChild, 24));
  document.querySelectorAll('div.card:not(.answer), a.card, .kpi').forEach(c => tilt(c, c, 8));
}
}
motion();
addEventListener('page:load', motion);
