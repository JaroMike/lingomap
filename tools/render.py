# Render a social graphic: python3 tools/render.py social/p1b.html social/out.png [width] [height]
import sys
from playwright.sync_api import sync_playwright
src, out = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
h = int(sys.argv[4]) if len(sys.argv) > 4 else 1350
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': w, 'height': h})
    import os; pg.goto('file://' + os.path.abspath(src)); pg.wait_for_timeout(500)
    pg.screenshot(path=out); b.close()
