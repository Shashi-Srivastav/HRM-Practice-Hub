{
const $ = id => document.getElementById(id);
const on = (id, event, fn) => $(id)?.addEventListener(event, fn);
const say = text => $('result').textContent = text;

on('sort', 'click', () => {
  const body = $('people').tBodies[0];
  body.dataset.dir = body.dataset.dir === '1' ? '-1' : '1';
  [...body.rows].sort((a, b) => body.dataset.dir * a.cells[0].textContent.localeCompare(b.cells[0].textContent))
    .forEach(row => body.append(row));
});
on('demo', 'submit', e => {
  e.preventDefault();
  const data = {};
  new FormData(e.target).forEach((v, k) => (data[k] ||= []).push(v.name ?? v));
  $('out').textContent = JSON.stringify(data, null, 2);
});
on('demo', 'reset', () => $('out').textContent = '');

on('single', 'click', () => say('Clicked'));
on('double', 'dblclick', () => say('Double clicked'));
on('context', 'contextmenu', e => { e.preventDefault(); say('Right clicked'); });
on('alert', 'click', () => { alert('Hello from alert'); say('Alert closed'); });
on('confirm', 'click', () => say(confirm('Continue?') ? 'Accepted' : 'Dismissed'));
on('prompt', 'click', () => say('Prompt value: ' + prompt('Your name?')));
on('delay', 'click', () => setTimeout(() => $('later').innerHTML = '<button data-testid="delayed">I appeared</button>', 3000));
on('enable', 'click', () => setTimeout(() => { $('target').disabled = false; $('target').textContent = 'Enabled button'; }, 3000));
on('target', 'click', () => say('Enabled button clicked'));
on('toast', 'click', () => {
  const t = document.createElement('div');
  t.className = 'toast'; t.dataset.testid = 'toast'; t.textContent = 'Saved successfully';
  document.body.append(t); setTimeout(() => t.remove(), 3000);
});
on('window', 'click', () => window.open('/', '_blank', 'width=500,height=500'));

on('open', 'click', () => $('modal').showModal());
on('close', 'click', () => $('modal').close());
document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => $('panel').textContent = b.dataset.tab);
on('drag', 'dragstart', e => e.dataTransfer.setData('text', 'item'));
on('drop', 'dragover', e => e.preventDefault());
on('drop', 'drop', e => { e.preventDefault(); $('drop').textContent = 'Dropped!'; });
on('add', 'click', () => $('list').insertAdjacentHTML('beforeend', `<li>Item ${$('list').children.length + 1}</li>`));
on('remove', 'click', () => $('list').lastElementChild?.remove());
on('load', 'click', () => { $('loaded').textContent = 'Loading...'; setTimeout(() => $('loaded').textContent = 'Data loaded', 3000); });
if ($('shadow')) $('shadow').attachShadow({ mode: 'open' }).innerHTML = '<input data-testid="shadow-input" placeholder="Inside shadow DOM">';

// Deliberate defects for the Bugs section. Do not fix.
on('b-count', 'click', () => $('b-num').textContent = +$('b-num').textContent + 2);
on('b-send', 'click', () => $('b-msg').textContent = $('b-mail').value ? 'Subscribed' : 'Enter an email');
on('b-all', 'change', e => [...document.querySelectorAll('.b-item')].slice(0, -1).forEach(b => b.checked = e.target.checked));
on('b-sort', 'click', () => [...$('b-list').children].sort((a, b) => a.textContent.localeCompare(b.textContent)).forEach(li => $('b-list').append(li)));
on('b-save', 'click', () => $('b-saved').textContent = 'Error: not saved');

}
