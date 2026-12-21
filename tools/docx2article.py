"""Turn the client drafts (docx) into clean HTML fragments, with their images, for the on-page reader."""
import subprocess, re, os, shutil, glob
from bs4 import BeautifulSoup
from PIL import Image
import sys
SRC = '/home/claude/articles-src'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'articles')
SLUGS = sys.argv[1:] or ['colorado','rangehood','dogfood','gardentub','plunge','kitchen','sparkling','still','dali','lijiang','shangrila','overnight','vsrah','magnesium']
DROP = re.compile(r'^\s*(meta\s*title|meta\s*description|title\s*tag|page\s*title)\s*:|^\s*https?://docs\.google\.com|^\s*contact us at china odyssey', re.I)
CREDIT = re.compile(r'^\s*\[?(image by|by .{2,40} on canva|image source|source:\s*https?://|photo by|image:)', re.I)
os.makedirs(OUT, exist_ok=True)
for s in SLUGS:
    tmp = f'/tmp/media-{s}'; shutil.rmtree(tmp, ignore_errors=True)
    src = f'{SRC}/{s}.docx' if os.path.exists(f'{SRC}/{s}.docx') else f'{SRC}/{s}.md'
    h = subprocess.run(['pandoc', src, '-t', 'html5', '--wrap=none', f'--extract-media={tmp}'], capture_output=True, text=True).stdout
    soup = BeautifulSoup(h, 'html.parser')
    mdir = f'{OUT}/media/{s}'; shutil.rmtree(mdir, ignore_errors=True); os.makedirs(mdir)
    n = 0
    for img in soup.find_all('img'):
        src = img.get('src', '')
        if not os.path.exists(src): img.decompose(); continue
        n += 1
        im = Image.open(src); im = im.convert('RGBA') if im.mode in ('P', 'LA') else im
        has_alpha = im.mode == 'RGBA' and im.getextrema()[3][0] < 255
        im.thumbnail((1200, 1200))
        name = f'{n:02d}.' + ('png' if has_alpha else 'jpg')
        (im if has_alpha else im.convert('RGB')).save(f'{mdir}/{name}', **({} if has_alpha else {'quality': 80}))
        new = soup.new_tag('img', src=f'articles/media/{s}/{name}', alt=img.get('alt') or '', loading='lazy')
        fig = soup.new_tag('figure'); fig.append(new)
        (img.find_parent('p') or img).replace_with(fig)
    for t in soup.find_all('span'): t.unwrap()
    for t in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'li']):
        txt = t.get_text(' ', strip=True)
        if (not txt and not t.find('img')) or DROP.search(txt): t.decompose()
        elif t.name == 'p' and CREDIT.search(txt) and len(txt) < 160:
            t['class'] = 'cap'                                    # keep the image credit as a caption
    first = soup.find(['h1', 'h2'])
    if first and first.name == 'h1': first.decompose()           # title already shows in the viewer header
    for h1 in soup.find_all('h1'): h1.name = 'h2'
    for a in soup.find_all('a'):
        a['target'] = '_blank'; a['rel'] = 'noopener nofollow'
        for k in list(a.attrs):
            if k not in ('href', 'target', 'rel'): del a[k]
    for t in soup.find_all(True):
        for k in ('style', 'id', 'width', 'height', 'data-custom-style'):
            if k in t.attrs: del t[k]
        if 'class' in t.attrs and t['class'] != 'cap' and t['class'] != ['cap']: del t['class']
    out = str(soup).replace('[]', '').replace('—', ', ').replace('–', '-')
    out = re.sub(r'\n{2,}', '\n', out).strip()
    open(f'{OUT}/{s}.html', 'w').write(out)
    kb = sum(os.path.getsize(f) for f in glob.glob(f'{mdir}/*')) // 1024
    print(f'{s}: {n} images ({kb} KB), {out.count("class=\"cap\"")} credits')
