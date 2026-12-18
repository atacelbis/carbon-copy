// The investigation is a set of physical records. No completed entry is consumed.
const slot='meridian-1958-v1'
let durable=true
function read(k){try{return JSON.parse(saveStore.getItem(k))}catch{return null}}
function store(k,v){try{saveStore.setItem(k,JSON.stringify(v))}catch{durable=false}}
const num=n=>String(n).padStart(2,'0')
const officer=id=>world.ranks.find(r=>r.record===id)
const floorOf=id=>officer(id)?.floor??(id%100)
const floorCode=f=>num(floorOf(f))
const rankAt=f=>world.ranks.find(r=>f<=r.last)
const localBoss=()=>rankAt(room.f)
const recordPlace=id=>officer(id)?.room||(id>100?world.annex[id%100]:floorName(id))
const stop=f=>world.stops.indexOf(f)
const band=f=>Math.floor((f-1)/10)
const floorName=f=>world.names[f-1]
const dirs={w:[0,-1],d:[1,0],s:[0,1],a:[-1,0]}
const pressed=new Set()
let ready=false,mode='title',choice=0,muted=!!read('cc-silent'),saved=read(slot),state,room,x,y
let face='front',flip=false,move=null,stride=0,action=null,notice='',until=0
let selected=0,filmPos=0
let page=0,backTo='play',bookFrom='play',tab=0,lineIndex=0,planRoom=1
let floorPick=1,flight=0,depart=0,code='',digit=0,error='',ending=0
let slots=[],travel=[],changed=0
const has=n=>state.found.includes(n)
// A pass and its endorsement are separate records on the same floor.
const checkpoints=[4,53,20,51,30,40,52,49,54]
const required=f=>f===50?54:[0,53,51,30,52][band(f)]
const access=f=>!required(f)||has(required(f))||state.prior.includes(required(f))
const nextGate=()=>checkpoints.find(id=>!has(id)&&!state.prior.includes(id))
let answer=0
function entryText(id){
 const body=world.entries[id][2],event=world.meetings[id]
 return event?body.replace('{reply}',event.replies[state.answers[id]]):body
}
function coda(){
 if(!has(52)||!has(51))return ''
 return [
  'Calder and the carbon go into evidence together.',
  'Calder gets her sister out before the first interview.',
  'The forged signatures survive. The witness stays unnamed.',
  'By morning, both day passes have disappeared.'
 ][state.answers[51]*2+state.answers[52]]
}
// Narrative time advances only when a lead is resolved. It never runs out.
function clockTime(){
 const times=[1397,1401,1408,1429,1463,1470,1481,1493,1514,1540,1552,1570,1578,1585,1612,1650,1679,1705,1721,1733,1760,1783,1794,1797,1799]
 let i=world.route.findIndex(([id])=>!has(id))
 return times[i<0?times.length-1:i]%1440
}
function stamp(){const t=clockTime();return num(Math.floor(t/60))+'.'+num(t%60)}
const task=()=>world.route.find(([id])=>!has(id))||world.route.at(-1)
const pace=158
function save(){
 if(day)return
 saved={...state,id:room.id,x,y}
 store(slot,saved)
}
function near(a,b){return Math.abs(a-x)+Math.abs(b-y)<=1}
function point(kind){return room.points.find(p=>p[2]===kind)}
function enter(id,where){
 if(mode!=='title')startPhase()
 room=world.rooms[id];[x,y]=where||room.start
 // A save from the old plan can point into a desk, a wall or thin air.
 if(!passable(x,y)||state.layout!==3)[x,y]=room.start
 state.layout=3
 if(!state.seen.includes(id))state.seen.push(id)
 face=id>100&&!room.wing?'back':'front';flip=false;action=move=null;travel=[];notice=''
 changed=performance.now();mode='play';pressed.clear();panels={};save()
}
function begin(resume){
 day=null
 state=resume?saved:{seen:[],found:[],ends:[]}
 state.answers??={}
 state.prior??=[...(has(20)?[51]:[]),...(has(40)?[52]:[])]
 if(resume&&state.layout!==3){
  // Move legacy landing saves into the department that now houses the office.
  const migrated=id=>({51:20,52:40,151:320,152:340})[id]??id
  state.id=migrated(state.id)
  state.seen=[...new Set(state.seen.map(migrated))]
  for(const r of world.ranks){
   if(has(r.floor)&&[53,54].includes(r.record))state.prior.push(r.record)
  }
 }
 // Coordinates from the earlier, differently sized halls do not transfer.
 const restore=resume&&(state.halls||state.id>=100)
 state.halls=true
 enter(resume?state.id:1,restore?[state.x,state.y]:null)
 if(!resume)mode='intro'
}
function inform(s){notice=s;until=performance.now()+3300;announce(s)}
function station(){
 return room.objs.find(([a,b,n])=>near(a,b)&&/^(selector|diskpack|channel|console|reader|desk|typing|writing|banker|phone|water|coat|fan|lunch|photo|crossword|plant|scope|clockin|printer|tape|log|board)/.test(n))
}
const asides={
 selector:'The register lights spell 312. My employee number.',
 console:'The lamps hold a pattern nobody has cleared.',
 channel:'A relay closes somewhere beyond the glass. Then another.',
 diskpack:'The label reads PAYROLL. Someone scraped off the date.',
 water:'A single bubble rises. Someone left two paper cups nested together.',
 coat:'A streetcar transfer falls out of the pocket. No return fare.',
 fan:'A thread tied to the cage turns in the draught.',
 lunch:'The apple is still white where someone bit it.',
 photo:'The glass is clean except for one small thumbprint.',
 crossword:'Every answer across is a name. None of them fit down.',
 phone:'A click on the line. Someone else is listening.',
 scope:'The trace jumps each time I breathe.',
 plant:'A little white label asks for water on Thursdays.',
 printer:'It prints the same sentence with a different name each time.',
 tape:'I can hear my own footsteps, a few seconds late.',
 log:'The signatures stop halfway down the page.',
 board:'Each blotter has a groove worn into it by the same hand.'}
function focus(){
 const p=room.points.find(([a,b,t])=>near(a,b)&&t!=='passage'&&(t!=='exit'||a===x&&b===y))
 if(p){
  let t=p[2]
  if(t==='record'&&point('passage')&&has(room.index))t='passage'
  return [t,...p.slice(0,2)]
 }
 const s=station()
 if(s)return [/^(typing|writing|banker)_/.test(s[2])?'desk':s[2].replace('_L',''),s[0],s[1]]
 return []
}
function prompt(){
 const [t]=focus()
 if(!t){
  if(room.landing)return 'A   '+floorName(room.f)+'      B   '+world.rooms[500+room.f].name
  if(room.wing)return 'HALL   Lifts      A   '+floorName(room.f)
  if(point('suite')&&has(room.index)&&!has(localBoss().record))return 'The side door is open. Enter the '+localBoss().room+'.'
  if(has(room.index))return 'Filed. Return to the exit arrow.'+(point('passage')?' Red marks a passage.':'')
  return 'Find the gold marker. Return at the floor arrow.'
 }
 const text={suite:has(room.f)?'Enter '+localBoss().room:'Locked / use the machine first',lift:'Step into Car 01',office:'Enter '+floorName(room.f),
 wing:'Explore '+world.rooms[500+room.f].name,lobby:'Return to lift lobby',
 exit:state.viaWing===room.f&&room.id<200?'Back to '+world.rooms[500+room.f].name:room.id>=200?'Back to '+floorName(room.f):'Return to lift hall',
 record:world.entries[room.index][1],passage:'Slip through to '+world.annex[room.f],selector:'Inspect selector console',channel:'Inspect channel cabinet',diskpack:'Inspect disk pack',
 reader:'Punch a blank card',desk:'Take a sip of coffee',console:[501,525].includes(room.id)?'Take the night run':'Inspect console'}
 return hint('E  /  ')+(text[t]||'Inspect '+t)
}
function showNote(id,from){
 page=id;backTo=from;mode='note';pressed.clear()
 speak(id)
 announce(world.entries[id][1]+'. '+entryText(id))
}
function collect(id){
 if(!has(id)){
  state.found.push(id);save()
  tone(614,.12);tone(821,.16,.06,'sine',.095)
 }
 showNote(id,'play')
}
function investigate(){
 const id=room.index
 if(id===52&&!has(51)){inform('Visit Calder in Personnel on 20 first.');return}
 if(has(id)){showNote(id,'play');return}
 const lock=world.locks[id]
 if(lock){
  const missing=lock[0].find(i=>!has(i))
  if(missing){
   inform('Missing evidence / '+floorCode(missing%100)+' '+recordPlace(missing))
   tone(140,.19);return
  }
 }
 if(world.meetings[id]){answer=0;mode='meeting';return}
 if(world.readers[id]){
  mode='reader';selected=0;error='';return
 }
 if(id===26){mode='film';filmPos=0;error='';return}
 validate(id)
}
function validate(id){
 if(world.locks[id]?.[1]){
  page=id;digit=0;code='';error='';mode='code';return
 }
 collect(id)
}
const cards=()=>[2,4,20,30,40,49,133].filter(has)
function feed(c){
 const ids=cards()
 if(c==='escape'){mode='play';return}
 if(dirs[c]){
  selected=(selected+('ds'.includes(c)?1:ids.length-1))%ids.length
  error='';tone(164,.08);return
 }
 if(c==='e'){
  if(ids[selected]!==world.readers[room.index][0]){
   error='Card returned. Authority not recognised.';tone(128,.32);return
  }
  for(let i=0;i<7;i++)tone(i%2?196:131,.04,.032,'square',i*.05)
  validate(room.index)
 }
}
function wind(c){
 if(c==='escape')mode='play'
 if(dirs[c]){
  const n=world.film.length
  filmPos=(filmPos+('ds'.includes(c)?1:n-1))%n
  error='';tone(190,.12,.045,'triangle')
 }
 if(c==='e'){
  if(world.film[filmPos][0]===88)collect(26)
  else{error='Unchanged. Find the altered connection.';tone(110,.18)}
 }
}
function deskAction(t,a,b){
 if(t==='desk'||t==='reader'){
  const coffee=t==='desk'
  action={type:coffee?'coffee':'punch',a,b,start:performance.now()}
  if(coffee){face='front';flip=a-b<x-y}
  inform(coffee?'The rim is still warm. There is lipstick on the other side.':'The punch cuts my employee number into a blank card.')
  if(!coffee)for(let i=0;i<6;i++)tone(131+i%2*43,.055,.045,'square',i*.095)
 }else inform(asides[t]||'The room has been left in a hurry.')
}
function use(){
 if(day){dayUse();return}
 const [t,a,b]=focus()
 move=null;travel=[];notice=''
 if(t==='lift'){
  const next=floorOf(task()[0])
  floorPick=access(next)?next:room.f
  boardLift()
 }else if(t==='wing'){tone(216);enter(500+room.f)}
 else if(t==='lobby'){tone(216);enter(room.f,[11,1])}
 else if(t==='office'){
  state.viaWing=room.wing?room.f:0
  tone(248);enter(100+room.f)
 }
 else if(t==='suite'){
  if(!has(room.f)){inform('Locked. Use the marked machine in this room first.');tone(120);return}
  tone(265);enter(300+room.f)
 }
 else if(t==='exit'){
  if(room.private)enter(100+room.f,[7,1])
  else if(room.id>=200){
   const office=world.rooms[100+room.f],[a,b]=office.points[1]
   enter(office.id,[a+1,b])
  }
  else{
   const target=state.viaWing===room.f?500+room.f:room.f
   const [u,v]=world.rooms[target].points[1]
   state.viaWing=0
   enter(target,u===0?[1,v]:[u,1])
  }
 }else if(t==='passage'){tone(103,.65,.12);enter(200+room.f)}
 else if(t==='record')investigate()
 else if(t==='console'&&[501,525].includes(room.id))openOps()
 else if(t)deskAction(t,a,b)
 else inform(prompt())
}
function passable(a,b){
 return a>=0&&b>=0&&a<room.w&&b<room.h&&!room.blocked.some(([u,v])=>a===u&&b===v)
}
function walk(c){
 const [dx,dy]=dirs[c],a=x+dx,b=y+dy
 face=dx+dy<0?'back':'front';flip=dx-dy<0;action=null;notice=''
 if(!passable(a,b)){
  if(point('exit')&&x===room.start[0]&&y===room.start[1]&&dy===1)use()
  else if(room.points.some(([u,v,t])=>u===a&&v===b&&['office','lift','suite','wing','lobby'].includes(t)))use()
  return
 }
 const [u,v]=project(x,y)
 stride=4-stride;move=still?null:{u,v,start:performance.now()}
 stepDue=performance.now()+pace
 x=a;y=b;tone(stride?103:94,.065,.035,'triangle')
 save()
}
function selectLift(){
 if(!access(floorPick)){inform('Clearance required');tone(120,.25);return}
 if(floorPick===room.f){leaveLift();return}
 depart=performance.now();flight=1600+Math.abs(stop(room.f)-stop(floorPick))*64
 mode='ride';tone(88,1,.07,'triangle')
}
function arrive(){enter(floorPick);chime()}
function noteClose(){
 hush()
 if(backTo==='book'){mode='book';return}
 if(page===50){mode='decision';choice=0;return}
 mode='play'
 if(point('suite'))inform('Side door released. Enter the '+localBoss().room+'.')
 if(point('passage')&&has(page))inform(hint('E  /  A narrow opening leads to ')+world.annex[room.f]+'.')
}
function openBook(){
 bookFrom=mode;mode='book';tab=0;planRoom=room.car?room.f:room.id;lineIndex=0;pressed.clear()
}
function listIds(){
 if(tab===0)return state.seen
 if(tab===1)return [...state.found].reverse()
 if(tab===4)return world.ranks.map(r=>r.record)
 if(tab===2)return state.found.filter(i=>world.items[i])
 return world.route.filter(([id])=>id===task()[0]||has(id)).map(([id])=>id)
}
function bookKey(c){
 if(c==='m'||c==='escape'){mode=bookFrom;page=room.index;return}
 if(c==='a'||c==='d'){
  tab=(tab+(c==='d'?1:4))%5
  lineIndex=tab===3?listIds().indexOf(task()[0]):0
  planRoom=room.car?room.f:room.id
  return
 }
 const ids=listIds()
 if(!ids.length)return
 const delta=c==='w'?-1:c==='s'?1:0
 if(tab===0){
  planRoom=ids[(ids.indexOf(planRoom)+delta+ids.length)%ids.length]
 }else{
  // The organisation chart runs from the chairman down to the shop floor.
  lineIndex=(lineIndex+(tab===4?-delta:delta)+ids.length)%ids.length
  if(c==='e'&&has(ids[lineIndex]))showNote(ids[lineIndex],'book')
 }
}
function inputCode(c){
 if(c==='escape'){mode='play';return}
 if(c==='a'||c==='Backspace'){code=code.slice(0,-1);error='';return}
 if(c==='w'||c==='s'||c==='d'){digit=(digit+(c==='s'?9:1))%10;return}
 if(c==='e'||/^\d$/.test(c)){
  const d=c==='e'?digit:Number(c)
  code+=String(d);digit=0;tone(390+d*42,.15)
  if(code.length===3){
   if(code===world.locks[page][1])collect(page)
   else{error='No match. Check your notebook.';code='';tone(103,.32)}
  }
 }
}
function finish(i){
 if(i===2&&!has(143)||i===3&&!has(133)){tone(125);return}
 ending=i;mode='ending'
 if(!state.ends.includes(i))state.ends.push(i)
 save();chime()
}
function press(c){
 if(!ready)return
 audioOn()
 if(c==='q'){toggleSound();return}
 if(c==='j'){musicOff=!musicOff;store('cc-radio-off',musicOff);return}
 if(c==='m'&&!day&&['play','code','lift','decision','reader','film','meeting'].includes(mode)){openBook();return}
 switch(mode){
 case 'title':
  if(c==='e')begin(!!saved)
  if(c==='n'&&saved)mode='reset'
  if(c==='d'){day=null;startDay()}
  if(c==='o'){day=null;operate()}
  break
 case 'reset':
  if(c==='e')begin(false)
  if(c==='escape')mode='title'
  break
 case 'intro':if(c==='e'||c==='escape')mode='play';break
 case 'play':
  travel=[]
  if(c==='e')use()
  else if(c==='r'&&day)day.speed=(day.speed+1)%3
  else if(c==='escape'){mode='pause';pressed.clear()}
  else if(dirs[c])walk(c)
  break
 case 'pause':
  if(c==='e'||c==='escape')mode='play'
  else if(c==='n')mode='title'
  break
 case 'lift':
  if(c==='escape')leaveLift()
  else if(c==='r')elevationView=!elevationView
  else if(c==='e')selectLift()
  else if(c==='w'||c==='s'){
   floorPick=world.stops[Math.max(0,Math.min(world.stops.length-1,stop(floorPick)+(c==='w'?1:-1)))]
  }else if(c==='a'||c==='d'){
   const n=floorPick
   floorPick=Math.max(1,Math.min(50,n+(c==='d'?10:-10)))
  }
  break
 case 'ride':if(c==='e')arrive();break
 case 'code':inputCode(c);break
 case 'reader':feed(c);break
 case 'film':wind(c);break
 case 'ops':opsKey(c);break
 case 'meeting':
  if(c==='escape')mode='play'
  else if(dirs[c])answer=1-answer
  else if(c==='e'){
   state.answers[room.index]=answer
   collect(room.index)
  }
  break
 case 'book':bookKey(c);break
 case 'note':
  if(c==='e'||c==='escape')noteClose()
  if(c==='r')speak(page)
  break
 case 'decision':
  if(c==='escape')mode='play'
  if(c==='w'||c==='s')choice=(choice+(c==='w'?3:1))%4
  if(c==='e'&&(choice<2||has(choice===2?143:133)))mode='confirm'
  break
 case 'confirm':
  if(c==='escape')mode='decision'
  if(c==='e')finish(choice)
  break
 case 'ending':
  if(c==='e')mode='play'
  if(c==='escape')mode='title'
 }
}
