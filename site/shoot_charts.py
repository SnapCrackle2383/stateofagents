"""Render the page's charts as PNGs for the long report (dist/charts/)."""
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'dist', 'charts')
jobs = [('sent-back', 'figure.chart', '01-where-the-money-came-from'),
        ('sent-back', 'table.recon', '01b-november-line-by-line'),
        ('headline', 'table.measures', '02-counts-of-agent-payment-money'),
        ('concentration', 'figure.chart', '03-one-seller'),
        ('purchases', 'figure.chart', '04-what-agents-bought'),
        ('mpp', 'figure.chart', '09-mpp-on-tempo'),
        ('retention', 'figure.chart', '10-new-sellers')]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1440, 'height': 1000}, device_scale_factor=2)
    pg.goto('file://' + os.path.join(HERE, '..', 'dist', 'preview.html'))
    pg.add_style_tag(content='details.data{display:none!important} figure.chart{padding:28px 32px 20px;background:#F7F7F4} table.recon,table.measures{background:#F7F7F4}')
    pg.wait_for_timeout(500)
    for sid, sel, name in jobs:
        el = pg.locator(f'#{sid} {sel}').first
        el.screenshot(path=os.path.join(OUT, name + '.png'))
        print(name)
    b.close()
