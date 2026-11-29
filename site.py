# Writes the GitHub Pages site into ./site: live HTML pages (sharp, full-resolution images) + thumbnails + the PDF.
import os, re, json, shutil, pymupdf
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'site')
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'thumbs'))
pdf = os.path.join(HERE, 'Receivables_Workbook.pdf')
d = pymupdf.open(pdf)
for i, p in enumerate(d, 1):
    z = 360 / p.rect.width
    p.get_pixmap(matrix=pymupdf.Matrix(z, z)).save(os.path.join(OUT, 'thumbs', f't{i:03d}.jpg'), jpg_quality=78)
sections = open(os.path.join(HERE, 'sections.html'), encoding='utf-8').read()
used = sorted(set(re.findall(r'src="(img/[^"]+)"', sections)))
for u in used:
    dst = os.path.join(OUT, *u.split('/'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(os.path.join(HERE, *u.split('/')), dst)
css = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read()
toc = json.load(open(os.path.join(HERE, 'toc.json'), encoding='utf-8'))
v = open(os.path.join(HERE, 'viewer.html'), encoding='utf-8-sig').read()
v = v.replace('__CSS__', css).replace('__TOC__', json.dumps(toc, ensure_ascii=False)).replace('__SECTIONS__', sections)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(v)
shutil.copy(pdf, os.path.join(OUT, 'Receivables_Workbook.pdf'))
open(os.path.join(OUT, '.nojekyll'), 'w').close()
open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8').write(
    '# The Receivables Workbook - IR Suite 5.0\n\n'
    'A page-flip web magazine of IR Suite 5.0 Integrated Receivables: 21 screens from capture to ERP posting, '
    'each with its screen and its annotated flow, plus AI Assist, a daily operator checklist and a glossary.\n\n'
    '- Read online: GitHub Pages (Settings > Pages > Deploy from branch `main`, folder `/`).\n'
    '- Click any screenshot or flow to enlarge it; click again for 100%.\n'
    '- `Receivables_Workbook.pdf` - print-ready landscape A4.\n'
    '- Keys: Left / Right arrows, Home / End, Esc. Link to a page with `#p<number>`.\n')
n = sum(len(fs) for _, _, fs in os.walk(OUT))
total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs)
print('pages', d.page_count, 'images', len(used), 'files', n, 'site MB', round(total / 1048576, 1))
