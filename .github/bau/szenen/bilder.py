# Rendert die Zeichnungen als Bilder: 16:9, 4:3, 1:1 (Google) und 1200x630 (Vorschau beim Teilen)
import sys,pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
H=pathlib.Path(__file__).parent;Z=H.parent.parent.parent/'bilder';Z.mkdir(exist_ok=True)
css=(H.parent/'stil.css').read_text().split('*{box-sizing')[0].split('}\n',2)[-1]
import json
S={m['slug']:m['bild'] for m in json.loads((H.parent/'meldungen.json').read_text())['meldungen'] if not (Z/(m['slug']+'.jpg')).exists()} # nur neue
G={'':(1600,900),'-4x3':(1200,900),'-1x1':(1200,1200),'-teilen':(1200,630)}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);
    for n,f in S.items():
        for e,(w,h) in G.items():
            g=b.new_page(viewport={'width':w,'height':h},color_scheme='light')
            js=(H/'held.js').read_text().split("q('#turtles')")[0] if f=='held.svg' else ''
            g.set_content(f'<html data-theme=light><style>{css}*{{margin:0}}svg.art,svg{{display:block;width:{w}px!important;height:{h}px!important}}body{{background:#ff9f93;background:linear-gradient(var(--s1),var(--s2))}}</style><body>{(H/f).read_text()}<script>{js}</script>')
            g.screenshot(path='/tmp/x.png');Image.open('/tmp/x.png').convert('RGB').save(Z/f'{n}{e}.jpg',quality=84,optimize=True,progressive=True);g.close()
    b.close()
