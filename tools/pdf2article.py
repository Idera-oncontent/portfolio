#!/usr/bin/env python3
"""Turn an exported PDF draft back into a clean HTML article for the on-page reader.

Reads font sizes and weights to rebuild headings, bold text and lists, and pulls out
the photos. Usage: python3 tools/pdf2article.py <pdf> <slug>
"""
import sys, re, os, html, statistics
import pymupdf as fitz

pdf, slug = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'articles')
MEDIA = os.path.join(OUT, 'media', slug)
SKIP = re.compile(r'^(published video:|meta (title|description)|title tag|page title|https?://docs\.google)', re.I)
BULLET = re.compile(r'^\s*([•●▪◦○\-–]|\d{1,2}[.)])\s*')

doc = fitz.open(pdf)
sizes = [round(s['size'], 1) for p in doc for b in p.get_text('dict')['blocks'] if b['type'] == 0
         for l in b['lines'] for s in l['spans'] if s['text'].strip()]
body = statistics.mode(sizes)

gaps = []
for pg in doc:
    ys = [l['bbox'] for b in pg.get_text('dict')['blocks'] if b['type'] == 0 for l in b['lines'] if ''.join(x['text'] for x in l['spans']).strip()]
    gaps += [round(b2[1] - b1[3]) for b1, b2 in zip(ys, ys[1:]) if 0 <= b2[1] - b1[3] < 40]
LINE_GAP = statistics.mode(gaps) if gaps else 3
parts, n_img, first_heading_seen = [], 0, False
os.makedirs(MEDIA, exist_ok=True)
from PIL import Image; import io
CAPS = re.compile(r"^[^a-z]{4,}$")
def isbold(s): return 'bold' in s['font'].lower() or bool(s['flags'] & 16)
para, prev = [], None
def flush():
    global para
    if para:
        text = ' '.join(para).strip()
        plain = re.sub('<[^>]+>', '', text)
        if BULLET.match(plain): parts.append('<ul><li>' + BULLET.sub('', plain) + '</li></ul>')
        elif plain and len(para) == 1 and len(plain) < 70 and not re.search(r'[.!?,:;"”]$', plain) and '<strong>' not in text and not plain[:1].islower(): parts.append(f'<h3>{html.escape(plain)}</h3>')
        elif plain: parts.append(f'<p>{text}</p>')
    para = []
for page in doc:
    for b in page.get_text('dict')['blocks']:
        if b['type'] == 1:
            if b['width'] < 180 or b['height'] < 120: continue
            flush(); n_img += 1; name = f'{n_img:02d}.jpg'
            im = Image.open(io.BytesIO(b['image'])).convert('RGB'); im.thumbnail((1200, 1200))
            im.save(os.path.join(MEDIA, name), quality=80)
            parts.append(f'<figure><img src="articles/media/{slug}/{name}" alt="" loading="lazy"></figure>')
            prev = None; continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans: continue
            plain = ''.join(s['text'] for s in l['spans']).replace('\u200b','').strip()
            if SKIP.search(plain): continue
            size = max(s['size'] for s in spans); bold = all(isbold(s) for s in spans)
            htm = ''.join((f"<strong>{html.escape(s['text'])}</strong>" if isbold(s) and not bold else html.escape(s['text'])) for s in l['spans']).replace('\u200b','').strip()
            y0, y1 = l['bbox'][1], l['bbox'][3]; h = y1 - y0
            heading = size >= body * 1.12 or ((bold or CAPS.match(plain)) and len(plain) < 100 and not plain.endswith(('.', ',')))
            if heading:
                flush()
                if size >= body * 1.45 and not first_heading_seen:
                    first_heading_seen = True
                elif not first_heading_seen and not parts:
                    first_heading_seen = True           # first big line is the title, shown in the header
                else:
                    t = html.escape(plain)
                    if CAPS.match(plain): t = ' '.join(w if len(w) <= 3 and w.isalpha() and w not in ('THE','AND','FOR','OF','TO','IN','ON','A','AN','YOU','ARE','NOT','HOW','WHY','WHO','ITS','OUR','BUT','WAS','HIS','HER','ONE','TWO') else w.capitalize() for w in plain.split()); t = html.escape(t)
                    parts.append(f'<h2>{t}</h2>' if size >= body * 1.45 else f'<h3>{t}</h3>')
                prev = None; continue
            new_para = prev is None or (y0 - prev) > max(LINE_GAP * 1.6, LINE_GAP + 4) or BULLET.match(plain)
            if new_para: flush()
            para.append(htm); prev = y1
        prev = None if prev is None else prev
    prev = None
flush()

out = '\n'.join(parts)
out = re.sub(r'</ul>\n<ul>', '', out)                          # join lists split across blocks
out = out.replace('</strong> <strong>', ' ').replace('—', ', ')
open(os.path.join(OUT, f'{slug}.html'), 'w').write(out)
if not n_img:
    os.rmdir(MEDIA)
print(f'{slug}: {len(parts)} blocks, {n_img} images, body text {body}pt')
