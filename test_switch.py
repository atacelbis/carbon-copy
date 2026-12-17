"""Run the verified Switch entry point in a browser harness. No console emulation."""
from pathlib import Path
import sys
from test_game import WALKER, URL, shutil, sync_playwright

ROOT=Path(__file__).resolve().parent
ROM=ROOT/'switch'/'romfs'
# Map the few host APIs to a canvas, virtual SD card and simulated controller.
HOST=r"""
const lcd=document.querySelector('canvas')
Object.defineProperty(window,'screen',{value:lcd})
const Switch={
 mkdirSync(){},readFileSync(k){
  const s=localStorage.getItem(k)
  return s===null?null:new TextEncoder().encode(s).buffer
 },
 writeFileSync(k,s){localStorage.setItem(k,s)},
 exit(){window.quit=true}
}
class Image extends window.Image{
 set src(v){super.src=v.replace('romfs:/','/')}
}
class Audio extends window.Audio{
 constructor(path){super(path.replace('romfs:/','/'))}
}
AudioContext.prototype.createOscillator=undefined
const device={connected:true,index:0,mapping:'standard',buttons:Array.from({length:16},()=>({pressed:false})),axes:[0,0,0,0]}
navigator.getGamepads=()=>device.connected?[device]:[]
// The walkthrough advances one physical step per simulated button press.
let padTime=0
const realNow=performance.now.bind(performance)
performance.now=()=>realNow()+padTime
function hit(i){
 padTime+=165
 device.buttons[i].pressed=true;pollPad(performance.now())
 device.buttons[i].pressed=false;pollPad(performance.now())
}
function send(c){
 if(/^\d$/.test(c)){
  for(let n=0;n<Number(c);n++)hit(12)
  hit(1)
 }else hit({e:1,escape:0,m:3,w:12,s:13,a:14,d:15,Backspace:4,q:8,j:6}[c])
}
"""
def run(p):
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--autoplay-policy=no-user-gesture-required'])
    pg=browser.new_page(viewport=dict(width=1280,height=720))
    errors=[]
    pg.on('pageerror',lambda error:errors.append(str(error)))
    def serve(route):
        url=route.request.url
        if url==URL:
            route.fulfill(body='<body style="margin:0"><canvas width="1280" height="720"></canvas></body>',content_type='text/html')
        elif url.startswith(URL) and (ROM/url.split('/')[-1]).is_file():
            route.fulfill(path=ROM/url.split('/')[-1])
        else:route.abort()
    pg.route('**/*',serve)
    def boot():
        pg.goto(URL)
        pg.add_script_tag(content=HOST+(ROM/'main.js').read_text(encoding='utf8'))
        pg.add_script_tag(content=WALKER.replace('key(','send(')+'\nexploreWings=true')
        pg.wait_for_function("typeof ready!=='undefined' && ready",timeout=6000)
    def shot(name):
        if '--gallery' in sys.argv:
            pg.screenshot(path=ROOT/'gallery'/('switch-'+name+'.png'))
    try:
        boot()
        shot('title')
        pg.evaluate("""
         hit(1);hit(1)
         check(room.id===1 && !zoomed,'start')
         device.axes[0]=.22;pollPad(performance.now())
         check(x===2,'stick drift')
         device.axes[0]=.93;pollPad(performance.now());device.axes[0]=0;pollPad(performance.now())
         check(x===3,'analog move')
         device.connected=false;pollPad(performance.now())
         check(mode==='pause','disconnect')
         device.connected=true;hit(9)
         check(mode==='play','resume')
        """)
        shot('lobby')
        pg.evaluate("visitWing(1);go('office');hit(1);go('record');hit(1);check(mode==='note'&&has(1),'first file')")
        pg.evaluate("hit(7);check(zoomed,'zoom');hit(13);check(zoomY>0,'pan');hit(0);check(mode==='note'&&!zoomed,'close zoom')")
        pg.evaluate("hit(1);hit(3);hit(4);check(tab===4,'left tab');hit(5);hit(3);leave();visit(2);visit(3);floor(6);go('record');hit(1)")
        pg.wait_for_function('voice && !voice.paused',timeout=5000)
        pg.evaluate("hit(2);hit(1);leave();hit(8);visit(4);hit(9)")
        pg.wait_for_function('!dirty')
        pg.evaluate("hit(2);hit(9);check(window.quit,'exit from title')")
        boot()
        # A truncated newer snapshot should not hide the last complete save.
        pg.evaluate("""localStorage.setItem(directory+'night-'+((sequence+1)%2)+'.json','{')""")
        boot()
        pg.evaluate("hit(1);check(room.id===4 && has(53) && muted,'resume after restart');go('lift');hit(1)")
        shot('lift')
        pg.evaluate("""
         hit(0)
         for(const f of [5,7,8,9,10,11,14,12,13,15,16,17,18,19,20])visit(f)
         floor(31,true)
         for(let f=21;f<=49;f++)visit(f)
         hit(3);hit(4)
        """)
        shot('book')
        pg.evaluate("""
         hit(3);visit(50)
         for(let i=0;i<4;i++)transmit(i)
         check(state.ends.length===4&&state.found.length===57&&state.seen.length===157,'full game')
        """)
        print('Controller walkthrough passed. All 157 spaces, 57 records, 4 endings, sound, zoom and save reload.')
    finally:
        browser.close()
        assert not errors,errors[:3]

if __name__=='__main__':
    with sync_playwright() as p:run(p)
