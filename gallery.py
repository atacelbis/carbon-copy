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
    shot('line',"""
      key('e');key('e');key('q')
      for(const f of [1,2,6])visit(f)
      floor(4);collectHere();go('suite');key('e')
    """)
    shot('landing',"""
      collectHere();leave();leave()
      for(const f of [14,12,13,17])visit(f)
      go('lift');key('e');key('e');key('e')
    """)
    shot('deck',"go('office');key('e');go('record');key('e');key('d')")
    shot('middle',"key('e');key('e');go('suite');key('e')")
    shot('chief',"go('record');key('e')")
    shot('car',"key('e');key('e');leave();leave();go('lift');key('e')")
    shot('ride',"key('e')")
    shot('bridge',"key('e')")
    shot('vault',"go('office');key('e')")
    shot('mainframe',"collectHere();leave();visit(26);floor(30)")
    shot('senior',"collectHere();leave();visit(36);visit(39);floor(40);collectHere();go('suite');key('e')")
    shot('atrium',"collectHere();leave();leave();go('lift');key('e');while(floorPick>41)key('s');key('e');key('e')")
    shot('map',"key('m')")
    shot('certification',"key('m');visit(45);visit(48);floor(49)")
    shot('executive',"collectHere();go('suite');key('e')")
    shot('hierarchy',"collectHere();key('m');key('a')")
    browser.close()

# Compare the four playable offices at their native pixel scale.
sheet=Image.new('RGB',(968,712),'#101f25')
for i,name in enumerate(('line','middle','senior','executive')):
    with Image.open('gallery/'+name+'.png') as shot_image:
        sheet.paste(shot_image.resize((480,352),Image.Resampling.NEAREST),(488*(i%2),360*(i//2)))
sheet.save('gallery/offices.png')
