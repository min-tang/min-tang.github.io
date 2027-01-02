"""Run python _checks/site.py from the repository root before publishing."""
from collections import Counter
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit

files = {p.as_posix() for p in Path('.').rglob('*') if p.is_file()
         and not p.parts[0].startswith(('.', '_'))}
pages = sorted(p for p in files if p.endswith('.html'))
ids = {}
refs = []
issues = []


def check_publications(source):
    seen = {}
    for entry in re.finditer(r'<li\b[^>]*>(.*?)</li>', source, re.S):
        line = source.count('\n', 0, entry.start()) + 1
        citation, _, details = entry.group(1).partition('<details')
        if details.count('class="intro"') != 1 or not re.search(
            r'<p>[^<]*[\u4e00-\u9fff]', details
        ):
            issues.append(f'Data/papers.html:{line} expected one Chinese introduction')
        # Ignore links and indexing notes, but keep venue, year and pages so
        # conference and journal versions of a paper remain distinct.
        citation = re.sub(r'<a\b.*?</a>', '', citation, flags=re.S)
        citation = unescape(re.sub(r'<[^>]*>', '', citation))
        citation = re.sub(r'\((?:ISTP|EI|SCI)收录\)', '', citation)
        key = ' '.join(citation.casefold().split()).rstrip(' ·.')
        if key in seen:
            issues.append(f'Data/papers.html:{line} duplicate of line {seen[key]}')
        seen[key] = line


class Page(HTMLParser):
    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        location = f'{page}:{self.getpos()[0]}'
        if 'id' in attrs:
            ids[page].append(attrs['id'])
        if tag == 'img' and not attrs.get('alt'):
            issues.append(f'{location} missing image description')
        for key in ('src', 'href', 'poster', 'data'):
            if attrs.get(key):
                refs.append((page, location, attrs[key].strip()))


for page in pages + ['README.md']:
    ids[page] = []
    source = Path(page).read_text(encoding='utf-8', errors='replace')
    parser = Page()
    parser.feed(source)
    parser.close()
    if page == 'Data/papers.html':
        check_publications(source)
    if page == 'README.md':
        refs.extend((page, page, url) for url in re.findall(r'\]\(([^)]+)\)', source))
    for anchor, count in Counter(ids[page]).items():
        if count > 1:
            issues.append(f'{page} duplicate id {anchor}')

for page, location, url in refs:
    parsed = urlsplit(url)
    if parsed.netloc and parsed.hostname != 'min-tang.github.io':
        continue
    if parsed.scheme not in ('', 'http', 'https'):
        continue
    path = posixpath.join('/', posixpath.dirname(page), unquote(parsed.path))
    target = posixpath.normpath(path).lstrip('/') if parsed.path else page
    if not target:
        target = 'README.md'
    elif target not in files:
        target += '/index.html'
    if target not in files:
        issues.append(f'{location} missing target {url}')
    elif parsed.fragment and target in ids and target != 'README.md':
        if unquote(parsed.fragment) not in ids[target]:
            issues.append(f'{location} missing anchor {url}')

print(f'{len(pages)} HTML pages + README, {len(refs)} references, {len(issues)} issues')
if issues:
    raise SystemExit('\n'.join(issues))
