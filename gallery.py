"""Capture the actual game screens used in the player guide."""
import base64
import io
import shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from test_game import GAME,URL,WALKER

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'))
    pg=browser.new_page(reduced_motion='reduce')
    pg.route('**/*',lambda r:r.fulfill(body=GAME,content_type='text/html') if r.request.url==URL else r.abort())
    pg.goto(URL)
    pg.wait_for_function('ready')
    pg.add_script_tag(content=WALKER)
    def shot(name,commands=''):
        if commands:pg.evaluate(commands)
        png=pg.evaluate("canvas.toDataURL().split(',')[1]")
        image=Image.open(io.BytesIO(base64.b64decode(png)))
        image.resize((960,704),Image.Resampling.NEAREST).save('gallery/'+name+'.png')
    shot('start')
    shot('deck',"""
      key('e');key('e');key('q')
      for(const f of [1,2,6,4,14,12,13,17])visit(f)
      floor(20);go('record');key('e');key('d')
    """)
    shot('car',"key('e');key('e');leave();go('lift');key('e')")
    shot('ride',"key('e')")
    shot('landing',"key('e')")
    shot('chief',"go('office');key('e');go('record');key('e')")
    shot('bridge',"key('e');key('e');leave();go('lift');key('e');key('e');key('e')")
    shot('vault',"go('office');key('e')")
    shot('mainframe',"collectHere();leave();visit(26);floor(30)")
    shot('atrium',"collectHere();leave();visit(36);visit(39);visit(40);go('lift');key('e');key('e');key('e')")
    shot('map',"key('m')")
    browser.close()
