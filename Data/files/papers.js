const query = document.querySelector('#query');
const toggleIntros = document.querySelector('#toggle-intros');
const intros = Array.from(document.querySelectorAll('details.intro'));

function updateIntroButton() {
  const visible = intros.filter(intro => !intro.closest('li').hidden);
  toggleIntros.disabled = !visible.length;
  const allOpen = visible.length && visible.every(intro => intro.open);
  toggleIntros.textContent = allOpen ? '收起全部中文简介' : '展开全部中文简介';
}

toggleIntros.addEventListener('click', () => {
  const visible = intros.filter(intro => !intro.closest('li').hidden);
  const expand = visible.some(intro => !intro.open);
  for (const intro of visible) intro.open = expand;
  updateIntroButton();
});
let pendingUpdate = false;
document.addEventListener('toggle', event => {
  if (!event.target.matches('details.intro') || pendingUpdate) return;
  pendingUpdate = true;
  requestAnimationFrame(() => {
    pendingUpdate = false;
    updateIntroButton();
  });
}, true);
const groups = Array.from(document.querySelectorAll('#years a'), link => {
  const heading = document.getElementById(link.hash.slice(1));
  const list = heading.nextElementSibling;
  const entries = Array.from(list.children, item => ({
    item, text: item.textContent.toLowerCase()
  }));
  return { link, heading, list, entries };
});

function filterPapers() {
  const terms = query.value.trim().toLowerCase().split(/\s+/);
  let total = 0;
  for (const { link, heading, list, entries } of groups) {
    let matches = 0;
    for (const { item, text } of entries) {
      item.hidden = !terms.every(term => text.includes(term));
      if (!item.hidden) matches++;
    }
    heading.hidden = list.hidden = link.hidden = matches === 0;
    total += matches;
  }
  document.querySelector('output').textContent = total === 1 ? '1 publication' : total + ' publications';
  updateIntroButton();
}

document.querySelector('#filter').hidden = false;
query.addEventListener('input', filterPapers);
filterPapers();
