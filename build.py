from pathlib import Path
p = Path(__file__).parent
s = p/'src'
html = (s/'index.template').read_text(encoding='utf-8').replace('__CATALOG__', (s/'catalog.json').read_text(encoding='utf-8')).replace('__ASSETS__', (s/'assets.json').read_text(encoding='utf-8'))
(p/'index.html').write_text(html, encoding='utf-8')
