#!/usr/bin/env python3
"""Builds the portfolio page from the files in content/.

You normally never run this yourself: Netlify runs it every time a file changes on GitHub.
To change words on the site, edit content/site.json, content/samples.json or content/brands.json.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).parent
E = html.escape
load = lambda name: json.loads((ROOT / 'content' / name).read_text(encoding='utf-8'))
site, catalog, brands = load('site.json'), load('samples.json'), load('brands.json')
SECTIONS, ITEMS = catalog['sections'], catalog['samples']
YT = lambda vid: f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'

# ---- card artwork (line drawings shown when a sample has no photo) ----
MOTIF = {
 'doc': '<rect x="70" y="30" width="100" height="130" rx="8"/><line x1="88" y1="62" x2="152" y2="62"/><line x1="88" y1="84" x2="152" y2="84"/><line x1="88" y1="106" x2="140" y2="106"/><line x1="88" y1="128" x2="148" y2="128"/>',
 'hood': '<rect x="100" y="20" width="40" height="45" rx="4"/><path d="M55 65h130l-18 35H73z"/><line x1="60" y1="150" x2="180" y2="150"/><path d="M95 125c0-10 10-10 10-20M120 125c0-10 10-10 10-20M145 125c0-10 10-10 10-20"/>',
 'tub': '<path d="M40 95h160v20a40 40 0 0 1-40 40H80a40 40 0 0 1-40-40z"/><path d="M60 95V55a15 15 0 0 1 30 0"/><line x1="75" y1="155" x2="70" y2="170"/><line x1="165" y1="155" x2="170" y2="170"/>',
 'plunge': '<rect x="45" y="70" width="150" height="80" rx="18"/><path d="M60 98c15-10 30 10 45 0s30 10 45 0 30 10 45 0"/><line x1="120" y1="30" x2="120" y2="55"/><line x1="100" y1="40" x2="140" y2="40"/>',
 'kitchen': '<rect x="40" y="60" width="160" height="90" rx="6"/><line x1="40" y1="90" x2="200" y2="90"/><circle cx="80" cy="75" r="7"/><circle cx="110" cy="75" r="7"/><rect x="140" y="100" width="45" height="40" rx="4"/>',
 'code': '<rect x="40" y="40" width="160" height="110" rx="10"/><line x1="40" y1="65" x2="200" y2="65"/><path d="M95 90l-20 18 20 18M145 90l20 18-20 18"/>',
 'bottle': '<path d="M108 28h24v26l10 16v86a10 10 0 0 1-10 10h-24a10 10 0 0 1-10-10V70l10-16z"/><line x1="98" y1="100" x2="142" y2="100"/><line x1="98" y1="130" x2="142" y2="130"/>',
 'play': '<rect x="40" y="45" width="160" height="100" rx="14"/><path d="M108 75l34 20-34 20z"/>',
 'desk': '<line x1="40" y1="80" x2="200" y2="80"/><line x1="80" y1="80" x2="80" y2="160"/><line x1="160" y1="80" x2="160" y2="160"/><rect x="95" y="40" width="50" height="34" rx="4"/>',
 'mountain': '<path d="M20 160l60-90 35 50 30-40 75 80z"/><circle cx="180" cy="50" r="16"/>',
 'care': '<path d="M120 150s-55-32-55-70a28 28 0 0 1 55-8 28 28 0 0 1 55 8c0 38-55 70-55 70z"/><line x1="120" y1="88" x2="120" y2="122"/><line x1="103" y1="105" x2="137" y2="105"/>',
 'drop': '<path d="M120 30c25 35 45 60 45 85a45 45 0 0 1-90 0c0-25 20-50 45-85z"/><path d="M100 120a20 20 0 0 0 20 20"/>',
 'moon': '<path d="M140 40a55 55 0 1 0 40 90 45 45 0 0 1-40-90z"/><circle cx="70" cy="50" r="3"/><circle cx="190" cy="60" r="3"/>',
 'column': '<line x1="60" y1="45" x2="180" y2="45"/><line x1="70" y1="160" x2="170" y2="160"/><line x1="85" y1="50" x2="85" y2="155"/><line x1="120" y1="50" x2="120" y2="155"/><line x1="155" y1="50" x2="155" y2="155"/><path d="M60 45l60-20 60 20"/>',
 'watch': '<circle cx="120" cy="100" r="45"/><line x1="120" y1="100" x2="120" y2="72"/><line x1="120" y1="100" x2="140" y2="110"/><rect x="105" y="30" width="30" height="25" rx="4"/><rect x="105" y="145" width="30" height="25" rx="4"/>',
 'chart': '<line x1="40" y1="160" x2="200" y2="160"/><line x1="40" y1="160" x2="40" y2="40"/><path d="M50 150c40-5 70-20 90-50s40-50 55-60"/>',
 'mail': '<rect x="40" y="55" width="160" height="100" rx="10"/><path d="M40 62l80 55 80-55"/>',
}
BG = {'pink': ('#fca1c8', '#523441'), 'green': ('#c8fca1', '#2f4a1f'), 'blue': ('#a1c8fc', '#1f3352')}


def cover(item, color):
    bg, ink = BG[color]
    m = MOTIF.get(item.get('motif', 'doc'), MOTIF['doc'])
    name = item['outlet'].split(',')[0]
    size = 26 if len(name) <= 12 else (21 if len(name) <= 18 else 17)
    return (f'<svg viewBox="0 0 240 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect width="240" height="150" fill="{bg}"/>'
            f'<circle cx="190" cy="40" r="78" fill="#fff" opacity=".28"/>'
            f'<g transform="translate(132 10) scale(.46)" fill="none" stroke="{ink}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{m}</g>'
            f'<text x="18" y="128" fill="{ink}" font-family="Montserrat,system-ui,sans-serif" font-weight="800" font-size="{size}">{E(name)}</text></svg>')

def card(i, item, color):
    kind = item['kind']
    script = item['sec'] in ('youtube', 'history') or item.get('art') == 'compounding' or 'script' in item['title'].lower()
    label = 'Spec' if item.get('spec') else 'Video' if item.get('yt') else 'Live' if item.get('url') else 'Script' if script else 'Draft'
    if item.get('yt'):
        media = cover(item | {'motif': 'play'}, color) + f'<img src="{YT(item["yt"])}" alt="" loading="lazy" onerror="this.remove()">'
    elif item.get('img'):
        media = cover(item, color) + f'<img src="{("thumbs/" + item["art"] + ".webp") if (ROOT / "public" / "thumbs" / (item["art"] + ".webp")).exists() else "img/" + item["img"]}" alt="" loading="lazy" decoding="async" onerror="this.remove()">'
    else:
        media = cover(item, color)
    stat = f'<span class="stat">{E(item["stat"])}</span>' if item.get('stat') else ''
    cta = 'Watch + read script' if item.get('yt') and item.get('art') else 'Watch' if item.get('yt') else 'Read'
    return (f'<button class="card" type="button" data-i="{i}">'
            f'<span class="media">{media}<span class="badge b-{label.lower()}">{label}</span>{stat}</span>'
            f'<span class="body"><span class="meta">{E(item["outlet"])}</span>'
            f'<span class="t">{E(item["title"])}</span>'
            f'<span class="d">{E(item["desc"])}</span>'
            f'<span class="go">{cta}</span></span></button>')


def more(n):  # sections show 3 cards, the rest sit behind this button
    return f'<button class="more" type="button" aria-expanded="false" data-label="See all {n}">See all {n}</button>' if n > 3 else ''

sections_html = []
for s in SECTIONS:
    cards = ''.join(card(i, it, s['color']) for i, it in enumerate(ITEMS) if it['sec'] == s['id'])
    sections_html.append(
        f'<section class="sec" id="{s["id"]}"><div class="wrap">'
        + (f'<div class="sh"><h2><a class="hl" href="#{s["id"]}" title="Link to this section">{E(s["name"])}<span class="tgw"><span class="dot af" style="background:var(--{s["color"]})"></span><span class="tg2">{E(s["tag"])}</span></span><span class="hk" aria-hidden="true">#</span></a></h2>' if s.get('tag') else f'<div class="sh"><h2><a class="hl" href="#{s["id"]}" title="Link to this section"><span class="dot" style="background:var(--{s["color"]})"></span>{E(s["name"])}<span class="hk" aria-hidden="true">#</span></a></h2>')+f'<p>{E(s["intro"])}</p></div>'
        f'<div class="grid">{cards}</div>{more(sum(1 for it in ITEMS if it["sec"] == s["id"]))}</div></section>')

count = str(len(ITEMS))
stats = ''.join(f'<li><b>{E(x["number"]).replace("{{COUNT}}", count)}</b><span>{E(x["label"])}</span></li>' for x in site['stats'])

# photo stats: up to 7 chips placed around the photo; on phones the 3rd, 6th and 7th move under the photo
SPOTS = ['c3', 'c2', 'c5', 'c4', 'c1', 'c6', 'c7', 'c8']
TINT = {'pink': 'k', 'green': 'g', 'blue': 'u', 'white': ''}
chips = site['photo_stats'][:8]
photo = ''.join(f'  <div class="chip {SPOTS[i]} {TINT.get(c.get("colour", "white"), "")}"><b>{E(c["number"])}</b>{E(c["label"])}</div>\n' for i, c in enumerate(chips))
under = chips  # on phones every chip shows in a row under the hero instead of floating on the photo
photo += (' </div>\n <div class="morechips" aria-hidden="true">'
          + ''.join(f'<div class="chip {TINT.get(c.get("colour", "white"), "")}"><b>{E(c["number"])}</b>{E(c["label"])}</div>' for c in under) + '</div>')

import os as _os
logos = ''.join(f'<li><img src="{E(("img/logos-sm/" + _os.path.splitext(_os.path.basename(b["logo"]))[0] + ".webp") if (ROOT / "public" / "img" / "logos-sm" / (_os.path.splitext(_os.path.basename(b["logo"]))[0] + ".webp")).exists() else b["logo"])}" alt="{E(b["name"])}" style="height:{int(b.get("height", 40))}px" decoding="async"></li>' for b in brands['brands'])
data = [{**{k: it.get(k) for k in ('kind', 'title', 'outlet', 'desc', 'url', 'yt', 'art', 'spec', 'ghost')}, 'st': (ROOT / 'content' / 'strategy' / f"{it.get('art')}.json").exists()} for it in ITEMS]
nav = ''.join(f'<a href="#{s["id"]}">{E(s.get("nav", s["name"]))}</a>' for s in SECTIONS)
li = site['linkedin']

page = (ROOT / 'template.html').read_text(encoding='utf-8')
for key, val in {'NAV': nav, 'HEADLINE': E(site['headline']), 'INTRO': E(site['intro']), 'STATS': stats,
                 'PHOTO_STATS': photo, 'BRANDS': logos, 'SECTIONS': '\n'.join(sections_html),
                 'EMAIL': E(site['email']), 'LOCATION': E(site['location']), 'LINKEDIN': E(li),
                 'LINKEDIN_SHORT': E(li.split('://')[-1].replace('www.', '', 1)),
                 'DATA': json.dumps(data, ensure_ascii=False).replace('</', '<\\/'), 'COUNT': count}.items():
    page = page.replace('{{' + key + '}}', val)
import shutil
sd=ROOT/'public'/'strategy'
shutil.rmtree(sd,ignore_errors=True);shutil.copytree(ROOT/'content'/'strategy',sd)
(ROOT / 'public' / 'index.html').write_text(page, encoding='utf-8')
print(f'Built public/index.html with {count} samples')
