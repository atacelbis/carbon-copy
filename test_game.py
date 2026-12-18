"""Play the shipped HTML through its input handler, with networking disabled."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

GAME = Path(__file__).with_name('Carbon-Copy.html').read_text(encoding='utf8')
URL = 'http://meridian.test/'
# A walker can see the floor grid but never sets the current room or inventory.
WALKER = """
function check(ok,msg) {
 if(!ok)throw Error(msg+' '+JSON.stringify({room:room.id,x,y,mode,page,floorPick,code,notice}))
}
function go(kind) {
 check(mode==='play','expected play before '+kind)
 const [a,b]=point(kind),q=[[x,y,'']],visited=new Set()
 for(const [i,j,path] of q){
  if(visited.has(i*100+j))continue
  visited.add(i*100+j)
  if(Math.abs(i-a)+Math.abs(j-b)<=(kind==='exit'?0:1)) {
   for(const k of path)key(k)
   check(focus()[0]===kind||kind==='record'&&focus()[0]==='passage','missing '+kind)
   return
  }
  for(const [c,[dx,dy]] of Object.entries(dirs))if(passable(i+dx,j+dy))q.push([i+dx,j+dy,path+c])
 }
 check(false,'cannot reach '+kind)
}
let exploreWings=false
function visitWing(f) {
 check(room.landing&&room.w===12&&room.h===3,'hall dimensions')
 go('wing');key('e');check(room.id===500+f,'B wing')
 go('office');key('e');check(room.id===100+f,'B to office')
 go('exit');key('e');check(room.id===500+f,'back to B')
 go('lobby');key('e');check(room.id===f,'back to lobby')
}
function floor(f,locked=false) {
 if(room.id!==f){
  go('lift');key('e');check(mode==='lift','call lift')
  check(room.car&&room.w===1&&room.h===1&&x===0&&y===0,'one tile inside car')
  check(saved.id===room.f&&!state.seen.includes(room.id),'landing save')
  const delta=stop(f)-stop(floorPick)
  for(let n=0;n<Math.abs(delta);n++)key(delta>0?'w':'s')
  check(floorPick===f,'wrong stop')
  key('e')
  if(locked){check(mode==='lift','gate bypass');key('escape');return}
  check(mode==='ride','depart');key('e');check(room.id===f,'arrival')
 }
 if(exploreWings&&!state.seen.includes(500+f))visitWing(f)
 go('office');key('e')
 check(room.id===100+f,'office')
}
function collectHere() {
 go('record');key('e')
 if(mode==='meeting'){
  key('m');key('m');check(mode==='meeting','return from notebook')
  if(!has(3))key('s')
  key('e')
  check(state.answers[room.index]===Number(!has(3)),'answer')
 }
 if(mode==='film'){
  key('e');check(mode==='film','wrong frame');key('d');key('m');key('m');key('d');key('e')
 }
 if(mode==='reader'){
  key('e');check(mode==='reader'&&error,'wrong card accepted')
  const card={20:4,30:20,40:30,49:40,50:49}[room.f]
  for(let i=0;i<cards().indexOf(card);i++)key('d')
  key('m');key('m');key('e')
 }
 if(mode==='code'){
  const answer={4:'629',12:'417',30:'311',39:'213'}[room.index]
  for(const k of '000')key(k)
  check(mode==='code'&&error&&code==='','reject incorrect digits')
  key('1');key('Backspace');key(answer[0]);key('m');key('d');key('e')
  check(mode==='note','re-read while keypad open')
  key('e');key('m')
  check(mode==='code'&&code===answer[0],'restore input')
  for(const k of answer.slice(1))key(k)
 }
 check(mode==='note'&&has(room.index),'record missing')
 key('e')
}
function leave(){
 const before=room.id
 go('exit');key('e')
 check(mode==='play'&&room.id===before-(before>=300?200:100),'exit')
}
function manager(){
 const f=room.f,gate={4:11,20:21,40:41,49:50}[f]
 check(!access(gate),'premature promotion')
 go('suite');key('e');check(room.private&&room.f===f,'same-floor office')
 collectHere();check(access(gate),'office clearance')
 leave()
}
function visit(f) {
 floor(f);collectHere()
 if(point('suite'))manager()
 if(point('passage')) {
  key('e');check(room.id===f+200,'secret door')
  collectHere();leave()
 }
 if(f!==50)leave()
}
function transmit(i) {
 check(mode==='decision','decision')
 for(let j=0;j<i;j++)key('s')
 key('e');check(mode==='confirm','review')
 key('escape');key('e');key('e')
 check(mode==='ending'&&state.ends.includes(i),'ending '+i)
 key('e');key('e');key('e')
}
"""

def run(p):
    browser = p.chromium.launch(executable_path=shutil.which('chromium'))
    pg = browser.new_page()
    errors = []
    pg.on('pageerror', lambda e:errors.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(body=GAME,content_type='text/html') if r.request.url==URL else r.abort())
    pg.goto(URL)
    pg.wait_for_function('ready', timeout=5000)
    pg.add_script_tag(content=WALKER)
    pg.keyboard.press('Enter')
    pg.wait_for_function("program==='title' && beat>0 && channel.volume>0",timeout=5000)
    assert pg.evaluate("radio.title.notes.length===128 && radio.title.bars.every(Boolean) && radio.opening.notes.length===128")
    for k in ['Enter','m','d','d','d','m','e']:
        pg.keyboard.press(k)
    # The previous station may still have a beat until the next audio tick.
    pg.wait_for_function("mode==='lift' && ac?.state==='running' && program==='car' && beat>0", timeout=5000)
    assert pg.evaluate("program==='car' && bank.flute.length===64")
    pg.wait_for_function('phaseAt===null')
    pg.keyboard.press('r')
    assert pg.evaluate('elevationView && mode==="lift" && slots.length>=50')
    pg.evaluate('''key('m');check(planRoom===1,'map while aboard')
      key('d');key('a');key('m')
      check(mode==='lift'&&elevationView,'return to elevation')
      key('escape')
      check(room.id===1&&x===landingSpot[0]&&y===landingSpot[1],'exit to landing')
      check(phaseAt!==null,'transition')
      key('e');key('e');check(room.id===1&&mode==='play','leave on same floor')
      key('e');key('r');key('d');key('e')
      check(mode==='lift'&&floorPick===11,'clearance in elevation')
      key('a');key('r');check(!elevationView&&floorPick===1,'back to panel')
    ''')
    pg.keyboard.press('j')
    pg.wait_for_function("musicOff && channel.volume===0 && !muted")
    pg.keyboard.press('j')
    pg.wait_for_function("!musicOff && channel.volume>0")
    for k in ['ArrowUp','Enter']:
        pg.keyboard.press(k)
    pg.wait_for_function("mode==='play' && room.id===2", timeout=5000)
    pg.wait_for_function("program==='lobby'")
    pg.evaluate("""
      floor(4);go('suite');key('e');check(room.id===104,'locked shift cage')
      go('record');key('e');check(mode==='play'&&!has(4),'missing evidence')
      leave();floor(11,true);floor(50,true)
      check(world.stops.every((f,i)=>f===i+1),'lift order')
      check(world.ranks.map(r=>r.floor).join(',')==='4,20,40,49','reporting order')
    """)
    pg.evaluate("exploreWings=true;visit(1);visit(2);visit(3);floor(6);go('record');key('e')")
    pg.wait_for_function("voice && voice.currentTime>0", timeout=5000)
    pg.keyboard.press('r')
    pg.wait_for_function("voice && voice.currentTime>0", timeout=5000)
    pg.evaluate("key('e');leave();key('q');visit(4);visit(5)")
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.add_script_tag(content=WALKER)
    pg.keyboard.press('e')
    assert pg.evaluate('mode==="play" && muted && room.id===5 && state.found.length===7 && access(11)')
    pg.evaluate("""
      exploreWings=true
      for(const f of [7,8,9,10,11,14,12,13,15,16,17,18,19,20])visit(f)
      floor(31,true)
      for(let f=21;f<=40;f++)visit(f)
      floor(50,true)
      for(let f=41;f<=50;f++)visit(f)
      for(let i=0;i<4;i++)transmit(i)
      key('m')
      for(const n of [157,57,18,24,4]){
       check(listIds().length===n,'book count '+n)
       key('s');key('w');key('d')
      }
      key('a');key('e');check(mode==='note'&&page===53,'shift copy')
      key('e')
      for(const id of [51,52,54]){
       key('w');key('e');check(mode==='note'&&page===id,'hierarchy evidence '+id)
       key('e')
      }
      key('m');check(mode==='decision','notebook return')
    """)
    print(pg.evaluate('({spaces:state.seen.length,records:state.found.length,endings:state.ends})'))
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.add_script_tag(content=WALKER)
    assert pg.evaluate('saved.ends.length===4 && saved.found.length===57 && saved.answers[51]===0 && saved.id===150')
    for k in ['n','Escape','n','e','e']:
        pg.keyboard.press(k)
    assert pg.evaluate('room.id===1 && !state.ends.length && !state.found.length && !access(11)')
    # A player who clicks on the door and then the marker should get the same
    # document as one using the keyboard. Exercise real-time walking here.
    def click(u,v):
        r=pg.locator("canvas").bounding_box()
        pg.mouse.click(r['x']+u*r['width']/480, r['y']+v*r['height']/352)
    click(92,62)
    pg.wait_for_function("room.id===101", timeout=5000)
    click(253,125)
    pg.wait_for_function("mode==='note' && has(1)", timeout=5000)
    click(106,314)
    click(128,239)
    pg.wait_for_function("room.id===1", timeout=5000)
    pg.evaluate("""
     for(const f of [2,6,4,14,12,13,17,20,22,26,30,36,39,40,45,48,49,50])visit(f)
     check(state.seen.every(id=>id<500),'direct route needs a side wing')
     check(state.found.length===24 && mode==='decision','direct story')
     key('s');key('s');key('e')
     check(mode==='decision','stencil branch locked')
     key('s');key('e');check(mode==='decision','test card branch locked')
     key('escape');leave();visit(43);visit(50);transmit(2)
    """)
    print('Direct route, optional backtracking and mouse pathfinding passed')
    # Simulate a pre-mezzanine save in a now much smaller room. Preserve
    # existing clearances and reset to a safe square, even from a removed cell.
    pg.evaluate("""
     localStorage.setItem(slot, JSON.stringify({
       id:119,x:3,y:6,seen:[1,19,119,40],found:[1,4,20,30,40],ends:[1]
     }))
    """)
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.add_script_tag(content=WALKER)
    pg.keyboard.press('e')
    assert pg.evaluate("room.id===119 && passable(x,y) && access(41) && access(21) && state.ends[0]===1")
    pg.evaluate("collectHere();leave();go('lift');key('e');while(floorPick!==22)key('w');key('e');key('e')")
    pg.wait_for_function("room.id===22")
    pg.evaluate("go('wing');key('e');check(room.id===522,'bridge')")
    # Real clicks on the offscreen direction tags walk the length of the
    # 24-tile gallery. The return trip exercises the opposite camera pan.
    click(458,284)
    pg.wait_for_function("room.id===122",timeout=8000)
    pg.keyboard.press('e')
    pg.wait_for_function("room.id===522")
    pg.evaluate("draw()")
    target=pg.evaluate("({x:slots[0].x+slots[0].w/2,y:slots[0].y+slots[0].h/2})")
    click(target['x'],target['y'])
    pg.wait_for_function("room.id===22",timeout=8000)
    pg.evaluate("go('lift');key('e')")
    pg.wait_for_function("mode==='lift'",timeout=8000)
    # A player in the previous edition's first mezzanine resumes in Calder's
    # real office. Retain the testimony, the other office and all clearances.
    pg.evaluate('''localStorage.setItem(slot,JSON.stringify({
      layout:2,prior:[],id:151,x:4,y:4,seen:[1,4,20,51,151,40,52,152,49],
      found:[1,4,20,51,30,40,52,49],answers:{51:1,52:0},ends:[2]
    }))''')
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.keyboard.press('e')
    assert pg.evaluate('''room.id===320 && room.f===20 && passable(x,y) &&
        access(11) && access(50) && state.seen.includes(340) &&
        state.seen.every(id=>world.rooms[id]) && state.answers[51]===1 &&
        state.answers[52]===0 && state.ends[0]===2 && world.stops.length===50''')
    # Exercise the browser polling loop too. A held X must open only once.
    pg.evaluate("""window.controller={index:0,connected:true,mapping:'standard',
        axes:[0,0,0,0],buttons:Array.from({length:16},(_,i)=>({pressed:i===3}))}
        navigator.getGamepads=()=>[controller]""")
    pg.wait_for_function("mode==='book' && padActive",timeout=3000)
    pg.evaluate("controller.buttons[3].pressed=false")
    pg.wait_for_function("buttonsHeld===0")
    pg.keyboard.press('m')
    assert pg.evaluate("!padActive && mode==='play'")
    # Earlier layout 3 saves may be far beyond the new lobby footprint.
    pg.evaluate("""localStorage.setItem(slot,JSON.stringify({
        layout:3,id:22,x:21,y:1,seen:[1,22],found:[1,4,20,51,53],ends:[1]
    }))""")
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.add_script_tag(content=WALKER)
    pg.keyboard.press('e')
    assert pg.evaluate('room.id===22 && x===6 && y===1 && has(51) && state.ends[0]===1')
    pg.evaluate("go('wing');key('e');go('office');key('e')")
    pg.reload()
    pg.wait_for_function('ready',timeout=5000)
    pg.keyboard.press('e')
    pg.keyboard.press('e')
    assert pg.evaluate('room.id===522 && passable(x,y)')
    print('Three legacy saves, return via B, booth, long corridor and music controls passed')
    # Night run in the 01 machine room, following the 704 procedure. Load Cards
    # refuses without Reset or a ready unit; a correct setup runs and prints on time.
    pg.evaluate("enter(501,[5,2]);key('e')")
    assert pg.evaluate("mode==='ops' && !ops.solo && ops.tut===-1 && ops.queue[0][0]==='TIME OFFICE CLOSE'")
    pg.evaluate("window.op=(c,r,k='e')=>{ops.col=c;ops.row=r;opsKey(k)};op(0,0);op(2,7)")
    assert pg.evaluate("ops.hopper[0]==='TIME OFFICE CLOSE' && !ops.cpu.job && ops.msg.startsWith('Press Reset')")
    pg.evaluate("op(2,6);op(2,7)")
    assert pg.evaluate("!ops.cpu.job && ops.msg.startsWith('TM-58 is not mounted')")
    pg.evaluate("op(1,0);op(1,0,'r');op(1,0);op(1,0);op(2,0);op(2,7)")
    assert pg.evaluate("ops.units[0].ring && ops.units[0].stage==='ready' && ops.cpu.state==='loaded' && ops.cpu.addr===2")
    pg.evaluate("op(1,0,'r')")
    assert pg.evaluate("ops.msg.startsWith('The ring can only') && ops.units[0].ring")
    pg.evaluate("op(2,8)")
    assert pg.evaluate("ops.cpu.state==='running' && !ops.cpu.fault")
    pg.evaluate("for(let i=0;i<3;i++)op(2,10)")
    assert pg.evaluate("ops.cpu.state==='done' && ops.cpu.addr===0o77777 && ops.spool.length===1")
    pg.evaluate("op(3,0);op(2,10);op(1,0);op(2,6)")
    assert pg.evaluate("ops.done[0][1]===0 && !ops.units[0] && ops.cpu.state==='idle'"),pg.evaluate("JSON.stringify([ops.done,ops.msg])")
    # A master reel left with its ring in is overwritten.
    pg.evaluate("while(!ops.queue.some(j=>j[0]==='NIGHT ROSTER'))spend(5)")
    pg.evaluate("ops.switches[0]=0;const r=ops.queue.findIndex(j=>j[0]==='NIGHT ROSTER');op(0,r);op(1,1);op(1,1,'r');op(1,1);op(1,1);op(2,7);op(2,8)")
    assert pg.evaluate("ops.cpu.job[0]==='NIGHT ROSTER' && ops.lost.includes('RS-3') && ops.cpu.fault")
    pg.evaluate("while(!ops.over)spend(15)")
    assert pg.evaluate("ops.over && ops.t===420 && read('cc-ops-best')>=1")
    pg.keyboard.press('Escape')
    assert pg.evaluate("mode==='play' && room.id===501")
    # Operate the 704 from the title: the tutorial walks through the first job.
    pg.evaluate("mode='title';localStorage.removeItem('cc-ops-tutored');key('o')")
    assert pg.evaluate("mode==='ops' && ops.solo && ops.tut===0 && !room")
    pg.evaluate("""for(let n=0;n<60&&ops.tut>=0;n++){
      const [c,r]=OPS_TUTORIAL[ops.tut];op(c,ops.tut===2?0:r,ops.tut===2?'r':'e')}""")
    assert pg.evaluate("ops.tut===-1 && read('cc-ops-tutored') && (ops.printer||ops.done.length) && !ops.lost.length"),pg.evaluate("[ops.tut,ops.msg]")
    pg.keyboard.press('Escape')
    assert pg.evaluate("mode==='title'")
    print('Night run: run sheets, tape unit and console procedure, 717, tutorial and operator mode passed')
    # Day Shift from the title: the floor fills, work flows between people and
    # the night-shift save is left alone.
    before=pg.evaluate("localStorage.getItem(slot)")
    pg.evaluate("mode='title';key('d')")
    assert pg.evaluate("day && mode==='play' && room.day && day.staff.length===26 && day.staff.every(p=>p.away)")
    pg.evaluate("day.speed=2;for(let i=0;i<70;i++){day.last=performance.now()-250;daySim(performance.now())}")
    assert pg.evaluate("day.staff.filter(p=>!p.away).length>20 && day.stats.memos>0 && day.stats.cards>0")
    pg.evaluate("const p=day.staff.find(s=>!s.away);x=p.x+1<room.w&&!day.blocked.has((p.x+1)+','+p.y)?p.x+1:x;y=p.y;key('e')")
    pg.evaluate("for(let i=0;i<400&&!day.over;i++){day.last=performance.now()-250;daySim(performance.now())}")
    assert pg.evaluate("day.over && day.staff.every(p=>p.away) && day.stats.runs>0 && day.stats.delivered>0")
    assert pg.evaluate("localStorage.getItem(slot)")==before
    pg.evaluate("key('escape');key('n')")
    assert pg.evaluate("mode==='title'")
    pg.keyboard.press('e')
    assert pg.evaluate("!day && room.id<1000")
    print('Day shift: arrivals, dictation, mail, keypunch, 704 runs, home time and separate save passed')
    assert not errors,errors[:3]
    browser.close()

if __name__=='__main__':
    with sync_playwright() as p:
        run(p)
