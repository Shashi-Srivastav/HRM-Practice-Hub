{
  const box = document.getElementById('mission');
  const key = `tasks-${box.dataset.section}`;
  const boxes = [...box.querySelectorAll('[data-task]')];
  let done = [];
  try { done = JSON.parse(localStorage.getItem(key)) || []; } catch {}
  const update = () => {
    const count = boxes.filter(b => b.checked).length;
    box.querySelector('.progress i').style.width = `${count / boxes.length * 100}%`;
    box.querySelector('.progress + p').textContent = count === boxes.length ? 'All tasks done for this screen.' : `${count} of ${boxes.length} done`;
    try { localStorage.setItem(key, JSON.stringify(boxes.filter(b => b.checked).map(b => b.dataset.task))); } catch {}
  };
  boxes.forEach(b => { b.checked = done.includes(b.dataset.task); b.onchange = update; });
  update();
}
