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
    shot('street',"key('e');key('e');key('q')")
    shot('studio',"go('wing');key('e')")
    shot('reception',"go('lobby');key('e');floor(1)")
    shot('line',"""
      collectHere();leave()
      for(const f of [2,6])visit(f)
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
    shot('section',"key('r')")
    shot('ride',"key('e')")
    shot('processing',"key('e')")
    shot('bridge',"go('wing');key('e')")
    shot('vault',"go('lobby');key('e');go('office');key('e')")
    shot('mainframe',"collectHere();leave();visit(26);floor(30)")
    shot('senior',"collectHere();leave();visit(36);visit(39);floor(40);collectHere();go('suite');key('e')")
    shot('partners',"collectHere();leave();leave();go('lift');key('e');while(floorPick>41)key('s');key('e');key('e')")
    shot('atrium',"go('wing');key('e')")
    shot('map',"key('m')")
    shot('certification',"key('m');go('lobby');key('e');visit(45);visit(48);floor(49)")
    shot('executive',"collectHere();go('suite');key('e')")
    shot('hierarchy',"collectHere();key('m');key('a')")
    shot('typing',"key('m');leave();leave();floor(15)")
    shot('wages',"leave();floor(8)")
    shot('committee',"leave();floor(37)")
    shot('channel',"leave();floor(25);leave();go('wing');key('e')")
    assert pg.evaluate('phaseAt===null')
    # Record an actual trip at a fixed 20 fps, including both fades.
    pg=browser.new_page(reduced_motion='no-preference')
    pg.clock.install()
    pg.set_content(GAME)
    pg.wait_for_function('ready')
    pg.evaluate("key('e');key('e');key('q')")
    start=pg.evaluate("Date.now()+1000")
    pg.clock.pause_at(start/1000)
    frames=[]
    for frame in range(129):
        if frame in (14,53):pg.evaluate("key('e')")
        if frame in (24,26,28,30,32,34,36):pg.evaluate("key('w')")
        if frame==39:pg.evaluate("key('r')")
        pg.clock.run_for(50)
        png=pg.evaluate("canvas.toDataURL().split(',')[1]")
        frames.append(Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB'))
    assert pg.evaluate("mode==='play'&&room.id===8&&phaseAt===null")
    frames[0].save('gallery/lift.gif',save_all=True,append_images=frames[1:],duration=50,loop=0)
    browser.close()

# Compare the four playable offices at their native pixel scale.
sheet=Image.new('RGB',(968,712),'#101f25')
for i,name in enumerate(('line','middle','senior','executive')):
    with Image.open('gallery/'+name+'.png') as shot_image:
        sheet.paste(shot_image.resize((480,352),Image.Resampling.NEAREST),(488*(i%2),360*(i//2)))
sheet.save('gallery/offices.png')
