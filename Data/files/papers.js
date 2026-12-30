const query = document.querySelector('#query');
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
}

document.querySelector('#filter').hidden = false;
query.addEventListener('input', filterPapers);
filterPapers();
