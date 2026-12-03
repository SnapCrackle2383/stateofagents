"""Render dist/preview.html with Playwright for design review (DESIGN.md section 9)."""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, '..', 'dist')
OUT = os.path.join(DIST, 'shots')
os.makedirs(OUT, exist_ok=True)
ids = sys.argv[1:] or ['top', 'findings', 'cards', 'headline', 'sent-back', 'concentration', 'purchases', 'trust', 'chains', 'mpp', 'gas', 'weekends', 'retention', 'back-office', 'predictions', 'method', 'dune']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    for name, vw, vh in [('d', 1440, 900), ('m', 390, 844)]:
        pg = b.new_page(viewport={'width': vw, 'height': vh}, device_scale_factor=1 if name == 'd' else 2)
        pg.emulate_media(reduced_motion='reduce')
        pg.goto('file://' + os.path.abspath(os.path.join(DIST, 'preview.html')))
        pg.wait_for_timeout(500)
        over = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        print(name, 'horizontal overflow px:', over, 'page height:', pg.evaluate('document.body.scrollHeight'))
        for i in ids:
            el = pg.query_selector('#' + i)
            if not el:
                continue
            el.screenshot(path=os.path.join(OUT, f'{name}_{i}.png'))
        pg.screenshot(path=os.path.join(OUT, f'{name}_full.png'), full_page=True)
    b.close()
print('ok')
