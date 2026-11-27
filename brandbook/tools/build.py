"""Assemble brandbook/index.html from src/book.html and the outlined logo symbols."""
import json, re, random, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
src = (root / 'src/book.html').read_text()
sym = json.loads((root / 'assets/logo/_symbols.json').read_text())

src = src.replace('{{WM_VB}}', sym['wordmark']['viewBox'])
src = src.replace('{{WM}}', sym['wordmark']['inner']).replace('{{WM_OFF}}', sym['wordmark_off']['inner'])

# Click wall drawing for the trade stand elevation
random.seed(7)
dots, cables, bulbs = [], [], []
for r in range(10):
    for c in range(10):
        x = 56 + c * 32; y = 128 + r * 16
        fill = '#141312' if (r + c) % 2 == 0 else '#F4F3EF'
        dots.append(f'<circle cx="{x}" cy="{y}" r="5.2" fill="{fill}" stroke="#8C8A86" stroke-width=".5"/>')
for c in range(10):
    x = 56 + c * 32; drop = 58 + random.randint(0, 40)
    cables.append(f'<line x1="{x}" y1="40" x2="{x}" y2="{drop}"/>')
    bulbs.append(f'<circle cx="{x}" cy="{drop + 5}" r="5"/>')
src = src.replace('{{CLICKWALL}}', ''.join(dots)).replace('{{CABLES}}', ''.join(cables)).replace('{{BULBS}}', ''.join(bulbs))

# Folio numbers in page order, and check the contents page against them
ids = re.findall(r'<section class="pg[^"]*" id="([^"]+)"', src)
n = iter(range(1, 999))
src = re.sub(r'\{\{N\}\}', lambda m: f'{next(n):02d}', src)
toc = dict(re.findall(r'<a href="#([^"]+)">.*?<span class="pp">(\d+)</span>', src))
for i, pid in enumerate(ids, 1):
    if pid in toc and int(toc[pid]) != i:
        print('TOC mismatch', pid, toc[pid], '->', i)
        src = re.sub(rf'(<a href="#{pid}">.*?<span class="pp">)\d+(</span>)', rf'\g<1>{i:02d}\2', src)
(root / 'index.html').write_text(src)
print(len(ids), 'pages', len(src) // 1024, 'KB')
# Standards-mode copy for local screenshots and the PDF export (the Artifact host adds its own doctype)
(root / '.preview.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + src)
