"""Touch-only smoke test for narrow Safari-sized viewports and rotation."""
from test_game import GAME, URL
from playwright.sync_api import sync_playwright
import shutil

def run(browser):
    pg=browser.new_page(is_mobile=True,has_touch=True,viewport={'width':390,'height':844})
    errors=[]
    pg.on('pageerror',lambda error:errors.append(str(error)))
    pg.route('**/*',lambda r:r.fulfill(body=GAME,content_type='text/html') if r.request.url==URL else r.abort())
    pg.goto(URL)
    pg.wait_for_function('ready',timeout=5000)
    def rotate(w,h):
        pg.set_viewport_size(dict(width=w,height=h))
        pg.evaluate('() => new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))')
        assert pg.evaluate('''[...document.querySelectorAll("canvas,button")].every(b=>{
            const r=b.getBoundingClientRect()
            return r.left>=0 && r.top>=0 && r.right<=innerWidth+1 && r.bottom<=innerHeight+1 &&
                   r.width>=44 && r.height>=44 && document.body.scrollWidth<=innerWidth &&
                   document.body.scrollHeight<=innerHeight+1
        })'''),(w,h)
    def tap(k):
        pg.locator(f'button[data-k="{k}"]').tap()
    def scene(u,v):
        r=pg.locator('canvas').bounding_box()
        pg.touchscreen.tap(r['x']+u*r['width']/480,r['y']+v*r['height']/352)
    for w,h in [(320,568),(375,667),(568,320),(667,320),(844,390),(390,664)]:
        rotate(w,h)
    tap('e')
    tap('e')
    pg.wait_for_function("mode==='play' && ac.state==='running'",timeout=5000)
    # Hold the rightward arrow for more than one step, then release.
    client=pg.context.new_cdp_session(pg)
    r=pg.locator('button[data-k="d"]').bounding_box()
    finger={'x':r['x']+r['width']/2,'y':r['y']+r['height']/2}
    client.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[finger]))
    pg.wait_for_function('x>=room.start[0]+2',timeout=2000)
    client.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    pg.wait_for_function('!pressed.size && !move',timeout=2000)
    scene(326,180)
    pg.wait_for_function("room.id===101",timeout=5000)
    scene(253,125)
    pg.wait_for_function("mode==='note' && has(1)",timeout=5000)
    rotate(844,390)
    tap('e')
    tap('m')
    tap('a')
    assert pg.evaluate("mode==='book' && tab===4")
    tap('m')
    tap('escape')
    tap('j')
    tap('q')
    assert pg.evaluate("mode==='pause' && musicOff && muted")
    tap('e')
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    tap('e')
    assert pg.evaluate("room.id===101 && has(1) && muted && musicOff")
    assert not errors,errors[:3]
    print('Touch controls, rotation, first exhibit, hierarchy, audio and saves passed.')
    browser.close()

if __name__=='__main__':
    with sync_playwright() as p:
        run(p.chromium.launch(executable_path=shutil.which('chromium')))
