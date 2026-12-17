// All game art, including the UI type, is drawn on a single integer pixel grid.
const box=(x,y,w,h,c)=>{ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
const center=(x,y,s,c,z=1)=>print(x-(measure(s,z)>>1),y,s,c,z)
const right=(x,y,s,c,z=1)=>print(x-measure(s,z),y,s,c,z)
function rectHit(x,y,w,h,fn){slots.push({x,y,w,h,fn})}
function button(x,y,s,c,fn){
 print(x,y,s,c)
 rectHit(x-3,y-5,measure(s)+7,18,fn)
}
function rule(x,y,w,c=sky){box(x,y,w,1,c)}
function marker(u,v,c){
 for(let j=0;j<5;j++){
  const r=Math.min(j,4-j)
  box(u-r-1,v+j-1,r*2+3,3,ink)
 }
 for(let j=0;j<5;j++){
  const r=Math.min(j,4-j);box(u-r,v+j,2*r+1,1,c)
 }
}
function xy(a,b){
 return [240-Math.floor((room.w-room.h)*12.5)+(a-b)*25,
   110+Math.round((15-room.w-room.h)*6.25)+Math.floor((a+b)*12.5)]
}
function sprite(src,col,row,u,v,mirror){
 ctx.save();ctx.translate(u,v)
 if(mirror)ctx.scale(-1,1)
 ctx.drawImage(images[src],col*50,row*108,50,108,-25,-93,50,108)
 ctx.restore()
}
const frame=(n,i,u,v,m=false)=>sprite('motion',i,tracks.indexOf(n),u,v,m)
function tile(n,u,v,t,mirror=false,phase=0){
 if(n.endsWith('_L')){n=n.slice(0,-2);mirror=!mirror}
 const pulse=still?0:Math.floor(t/145)
 if(n==='tape'||n==='printer')frame(n,still?0:(Math.floor(t/(n==='tape'?120:240))+phase)%8,u,v,mirror)
 else if(n==='door')frame('door',phase,u,v,mirror)
 else if(world.extra.includes(n)){
  const col=n==='lift'?phase:world.animated.includes(n)?pulse%8:0
  sprite('plaza',col,world.extra.indexOf(n),u,v,mirror)
 }else ctx.drawImage(images[n+(mirror?'_L':'')],u-25,v-93)
}
function hero(u,v,t,phase){
 const tick=action?Math.floor((t-action.start)/90):0
 if(move)frame(face==='front'?'walk':'away',phase,u,v,flip)
 else if(action?.type==='coffee')frame('coffee',still?4:[0,1,2,3,4,4,5,5,5,5,5,5,6,7,7,0][tick],u,v,flip)
 else tile(face+'1',u,v,t,flip)
}
function clockHands(u,v,mirror,punch,t){
 const cx=u+(mirror?-11:10),cy=v-(punch?50:56)
 for(let dy=-5;dy<=5;dy++){
  const h=dy===-5||dy===5?2:4
  box(cx-h,cy+dy,2*h+1,1,cream)
 }
 const minute=clockTime()
 for(const [angle,len,c] of [[minute/720,3,ink],[minute/60,5,ink],[(still?0:Math.floor(t/1000))/60,5,rust]]){
  for(let j=0;j<=len;j++)box(cx+Math.round(Math.sin(angle*6.283)*j*.85),cy-Math.round(Math.cos(angle*6.283)*j),1,1,c)
 }
}
function showRoom(t){
 if(move&&t-move.start>=pace)move=null
 if(action&&t-action.start>=1440)action=null
 for(let j=0;j<room.h;j++)for(let i=0;i<room.w;i++){
  const [u,v]=xy(i,j)
  if(i===room.w-1||j===room.h-1)tile('floor_slate',u,v+8,t)
  let material=room.floor
  if(room.id<100){
   const [la,lb]=room.points[0],[da,db]=room.points[1]
   const runner=la===0&&da===0?i===1:lb===0&&db===0?j===1:
    la===0?i===da&&j<=lb||j===lb&&i<=da:j===db&&i<=la||i===la&&j<=db
   if(runner)material=room.f>40?'ivory':'petrol'
  }
  if(room.id>=200)material='cold'
  tile('floor_'+material,u,v,t)
 }
 const give=room.id<100?room.points[1]:point('exit')
 if(room.id>=100){
  const [u,v]=xy(give[0],give[1])
  for(let i=0;i<9;i++)box(u+4-i,v-3+(i>>1),2,2,ink)
  box(u-5,v-3,2,6,ink);box(u-5,v+2,11,2,ink)
 }
 for(const [a,b,n,d] of room.walls){
  const [u,v]=xy(a,b)
  let phase=0
  if(['lift','door'].includes(n)){
   const close=near(a,b)
   const prev=panels[n]??0,limit=close?7:0
   phase=panels[n]=still?limit:prev+Math.sign(limit-prev)
  }
  const open=room.id>100&&point('passage')&&has(room.index)&&point('record')[0]===a&&point('record')[1]===b
  tile(open?'wall_open':(n==='door'||world.extra.includes(n))?n:'wall_'+n,u,v,t,!!d,phase)
  if(n==='clock'||n==='clockin')clockHands(u,v,d,n==='clockin',t)
  if(n==='lift'){
   const X=u+(d?-11:11)
   box(X-7,v-75,15,10,ink);center(X,v-74,num(room.f),gold)
  }
 }
 for(const [a,b,n] of room.objs){
  const [u,v]=xy(a,b)
  ctx.globalAlpha=.36
  for(let i=-7;i<=7;i++){
   const r=15-Math.abs(i)*2
   box(u-r-3,v+i,2*r,1,ink)
  }
  ctx.globalAlpha=1
 }
 let [sx,sy]=xy(x,y),phase=0
 if(move){
  const p=(t-move.start)/pace
  sx=Math.round(move.u+(sx-move.u)*p);sy=Math.round(move.v+(sy-move.v)*p)
  phase=(stride+Math.floor(p*4))%8
 }
 box(sx-9,sy-1,18,3,steel);box(sx-6,sy-2,12,5,steel)
 const objs=room.objs.concat([[x,y,'player']]).sort((a,b)=>a[0]+a[1]-b[0]-b[1])
 for(const [a,b,n] of objs){
  if(n==='player'){hero(sx,sy,t,phase);continue}
  const [u,v]=xy(a,b)
  if(a+b>x+y){
   const [l,top,r,bt]=bounds[n]||[-18,-42,18,6]
   if(u+l<sx+5&&u+r>sx-5&&v+top<sy-3&&v+bt>sy-51)ctx.globalAlpha=.26
  }
  if(action?.type==='punch'&&a===action.a&&b===action.b)
   frame('punch',still?7:Math.min(7,Math.floor((t-action.start)/90)),u,v,n.endsWith('_L'))
  else tile(n,u,v,t,false,a+b)
  if(n==='phone'&&[112,119,139].includes(room.id)&&!has(room.index)&&point('record')[0]===a&&point('record')[1]===b){
   const dt=t-changed,cycle=dt%6100
   if(!still&&(cycle<365||cycle>505&&cycle<865)){
    for(const side of [-1,1]){
     const offset=side*(9+Math.floor(dt/80)%2)
     box(u+offset,v-33,1,4,gold)
     box(u+offset-side,v-34,1,1,gold);box(u+offset-side,v-29,1,1,gold)
    }
   }
  }
  ctx.globalAlpha=1
 }
 if(room.id>=100){
  const [u,v]=xy(...give),label=room.id>=200?'BACK':'HALL'
  box(u-40,v+10,34,12,mint);center(u-23,v+12,label,ink)
  rectHit(u-43,v+7,40,19,()=>approach(give[0],give[1],true))
 }
 for(const [a,b,k] of room.points){
  if(k==='passage'||k==='exit')continue
  const [u,v]=xy(a,b)
  if(k==='record'){
   let name=room.objs.find(([i,j])=>a===i&&b===j)?.[2]
   const high=name?(bounds[name]||[0,-39])[1]:-65
   const height=Math.max(30,v+high-10)
   const secret=point('passage')&&has(room.index)
   const mx=u+(name?0:-11)
   marker(mx,height,secret?red:has(room.index)?mint:gold)
   rectHit(mx-9,height-7,19,21,()=>approach(a,b,true))
  }else{
   const label=k==='lift'?'LIFT':num(room.f)
   const X=u+(a===0?-11:11)
   box(X-15,v-94,30,11,k==='lift'?gold:mint);center(X,v-92,label,ink)
  }
 }
 box(0,0,480,24,steel);box(0,0,43,24,rust)
 center(22,5,num(room.f),cream,2)
 print(53,8,floorName(room.f).toUpperCase(),cream)
 center(240,8,stamp(),gold)
 right(468,8,room.id<100?'LIFT HALL':room.id>=200?room.name.toUpperCase():world.zones[band(room.f)],mint)
 const taskId=task()[0]
 box(0,303,480,49,steel);rule(0,303,480,slate)
 print(12,311,t<until&&notice?notice:prompt(),gold)
 print(12,327,has(50)?'50  Reopen the line or keep exploring.':'NEXT  '+num(taskId%100)+'  '+task()[1],paper)
 button(361,327,'M  Notebook',mint,()=>key('m'))
 button(442,327,'ESC',mint,()=>key('escape'))
}
function title(){
 ctx.drawImage(images.skyline,0,0)
 box(12,18,249,315,ink);box(12,18,249,4,red)
 print(28,41,'MERIDIAN   /   RESEARCH LABORATORIES',mint)
 wordmark()
 print(29,178,'A NIGHT IN FIFTY-TWO STOREYS',gold)
 rule(28,198,216,slate)
 print(28,212,'16 OCT 1958    /    23.17',mint)
 box(28,237,215,25,red);center(136,246,saved?'E   Continue   /   '+num(saved.id%100):'E   Begin night shift',ink)
 rectHit(28,237,215,25,()=>key('e'))
 if(saved)button(28,273,'N   New investigation',cream,()=>key('n'))
 button(28,306,muted?'Q   Sound off':'Q   Sound on',mint,()=>key('q'))
 right(242,306,'02.00',sky)
}
function modal(title,body,foot='E    Continue'){
 box(38,65,404,222,ink);box(42,69,396,214,paper)
 box(42,69,5,214,rust)
 print(63,90,title,ink,2)
 rule(63,115,352,sky)
 paragraph(63,131,body,57,ink,13)
 button(64,257,foot,rust,()=>key('e'))
 button(360,257,'ESC',slate,()=>key('escape'))
}
function liftScreen(){
 box(10,10,460,332,steel)
 print(24,23,'CAR   01',gold,2);print(145,28,'MERIDIAN  /  LIFT DIRECTORY',paper)
 right(455,28,'FROM '+num(room.f),mint)
 for(let i=0;i<5;i++){
  const u=23+i*88
  center(u+39,56,['GENERAL','PERSONNEL','DATA','CONTROL','BOARD'][i],mint)
  for(let j=0;j<10;j++){
   const f=i*10+10-j,v=70+j*19,active=f===floorPick,open=access(f)
   box(u,v,79,16,active?gold:open?slate:ink)
   center(u+38,v+5,num(f),active?ink:open?cream:sky)
   if(!open)print(u+65,v+5,'-',active?ink:red)
   else if(state.seen.includes(f))print(u+6,v+5,'•',active?ink:mint)
   if(task()[0]%100===f)print(u+64,v+5,'*',active?rust:gold)
   rectHit(u,v,79,16,()=>{if(floorPick===f)selectLift();else floorPick=f})
  }
 }
 print(24,270,num(floorPick)+'  '+floorName(floorPick),cream,2)
 const limit=[4,20,30,40,49][level()]
 print(24,294,access(floorPick)?'Clearance accepted.    * Current lead':'Locked. Next clearance at '+num(limit)+' / '+floorName(limit),access(floorPick)?mint:red)
 button(24,319,'E   Go',gold,()=>key('e'));print(95,319,'W S  Floor    A D  Bank',paper)
 button(282,319,'M   Book',mint,()=>key('m'));button(387,319,'ESC  Exit',mint,()=>key('escape'))
}
function ride(t){
 const p=Math.min(1,(t-depart)/flight)
 const n=Math.round(room.f+(floorPick-room.f)*p)
 box(0,0,480,352,ink)
 ctx.drawImage(images.skyline,268,0,212,352,268,0,212,352)
 const yy=49+(50-(still?floorPick:n))*5
 box(268,yy,212,1,gold);box(261,yy-3,7,7,red)
 print(23,54,'MERIDIAN    /   NO. 1',gold)
 print(19,85,num(n),cream,8)
 print(23,170,'TO  '+num(floorPick)+'   '+floorName(floorPick),mint)
 rule(23,200,211,slate)
 print(23,220,'NOW PLAYING',sky)
 print(23,237,muted||musicOff?'Speaker off':radio.car.name,cream)
 button(23,305,'E   Skip ride',gold,()=>key('e'))
 if(p>=1)arrive()
}
function tapeDeck(){
 const time=voice?.currentTime||0,progress=voice?.duration?time/voice.duration:0
 box(253,236,173,53,ink)
 box(255,238,169,49,steel)
 for(const cx of [278,320]){
  for(let i=-16;i<=16;i++){
   const r=Math.round(Math.sqrt(256-i*i))
   box(cx-r,262+i,2*r+1,1,paper)
   if(Math.abs(i)<13){
    const core=Math.round(Math.sqrt(169-i*i))
    box(cx-core,262+i,2*core+1,1,slate)
   }
  }
  for(let i=0;i<3;i++){
   const a=i*2.0944+(still?0:time*3)
   box(cx+Math.round(Math.cos(a)*8)-2,260+Math.round(Math.sin(a)*8),5,5,ink)
  }
  box(cx-2,260,5,5,paper)
 }
 rule(276,278,47,paper)
 print(350,249,'WIRE / '+num(page),paper)
 box(350,265,58,2,slate);box(350,265,Math.round(58*progress),2,gold)
 print(350,273,muted?'MUTED':voice&&!voice.paused?'PLAY':'STOP',mint)
 box(410,248,5,7,voice&&!voice.paused?red:ink)
}
function note(){
 box(30,19,420,314,paper);box(30,19,7,314,rust)
 for(let j=0;j<14;j++)box(42,30+j*22,4,4,slate)
 const [item,name,body]=world.entries[page]
 print(59,37,'MERIDIAN   /   '+(wire[page]?'WIRE TRANSCRIPT':'EXHIBIT')+'   '+num(page%100),rust)
 right(427,37,world.items[page]?'IN BAG':'ON FILE',slate)
 print(59,63,name,ink,measure(name,2)>367?1:2);rule(59,88,368,sky)
 paragraph(59,103,body,60,ink,13)
 if(world.items[page])print(59,261,'+   '+world.items[page],pine)
 if(wire[page]){
  button(59,280,muted?'Q   Enable audio':'R   Replay audio',rust,()=>key(muted?'q':'r'))
  tapeDeck()
 }else{
  const found=state.found.indexOf(page)+1
  box(315,250,111,31,slate);box(316,251,109,29,paper)
  center(370,256,'EXHIBIT '+num(found),slate)
  rule(321,267,99,slate)
  center(370,271,'E. VALE / M.R.L.',slate)
 }
 rule(59,297,368,sky)
 button(59,310,'E   '+(backTo==='book'?'Back to notebook':page===50?'Choose transmission':'File in notebook'),rust,()=>key('e'))
 right(426,310,num(page%100)+' / '+floorName(page%100),slate)
}
function pin(){
 const [,,label]=world.locks[page]
 box(41,38,398,275,steel);box(41,38,398,5,red)
 print(64,61,world.entries[page][0]==='phone'?'OUTSIDE LINE':'CARD VALIDATION',cream,2)
 print(64,94,label,mint)
 for(let i=0;i<3;i++){
  box(161+i*57,118,45,47,ink)
  print(174+i*57,131,code[i]||((i===code.length)?String(digit):'-'),code[i]?cream:gold,3)
 }
 center(240,183,error||'Type three digits or use the keys below.',error?gold:mint)
 for(let i=0;i<10;i++){
  box(70+34*i,207,30,24,digit===i?gold:slate)
  center(85+i*34,216,''+i,digit===i?ink:cream)
  rectHit(70+34*i,207,30,24,()=>key(String(i)))
 }
 print(67,252,'W S  Select    E  Enter    A  Erase',paper)
 button(67,284,'M  Check notebook',gold,()=>key('m'));button(345,284,'ESC  Back',mint,()=>key('escape'))
}
function mapPage(){
 const r=world.rooms[planRoom]
 print(28,84,'TOWER',slate);print(221,84,'SURVEY   /   '+state.seen.length+' OF 103',slate)
 for(let i=1;i<=50;i++){
  const u=28+Math.floor((i-1)/10)*32,v=102+(9-(i-1)%10)*17
  const seen=state.seen.includes(i)
  box(u,v,28,14,r.f===i?rust:seen?pine:'#c5cdbf')
  center(u+14,v+4,seen?num(i):'--',seen?cream:slate)
  if(has(i))box(u+24,v+1,3,3,gold)
  if(seen)rectHit(u,v,28,14,()=>{
   const spaces=[i,i+100,i+200].filter(id=>state.seen.includes(id))
   planRoom=spaces[(spaces.indexOf(planRoom)+1)%spaces.length]
  })
 }
 const size=Math.floor(154/Math.max(r.w,r.h))
 const ox=221,oy=112
 for(let i=0;i<r.w;i++)for(let j=0;j<r.h;j++){
  const u=ox+i*size,v=oy+j*size
  const blocked=r.blocked.some(([a,b])=>a===i&&b===j)
  box(u,v,size-1,size-1,blocked?slate:'#c5cdbf')
  const point=r.points.find(([a,b])=>a===i&&b===j)
  if(point)center(u+size/2,v+size/2-4,({lift:'L',record:'*',office:'D',exit:'D'})[point[2]],blocked?cream:ink)
  if(planRoom===room.id&&x===i&&y===j)box(Math.floor(u+size/2)-3,Math.floor(v+size/2)-3,7,7,rust)
 }
 print(221,98,num(r.f)+'  '+r.name,ink)
 print(28,284,'W/S  Browse   Gold  Filed',rust)
 print(221,284,'L Lift  D Door  * Record  Red You',ink)
}
function book(){
 box(9,9,462,334,paper);rectHit(400,14,60,20,()=>key('m'))
 print(26,22,'VALE   /   FIELD BOOK',ink,2);right(450,25,'M  Close',rust)
 ;['MAP','FINDINGS','ITEMS','TASKS'].forEach((s,i)=>{
  const u=25+i*108;box(u,50,105,20,i===tab?rust:slate)
  center(u+52,56,s,cream)
  rectHit(u,50,105,20,()=>{tab=i;lineIndex=i===3?listIds().indexOf(task()[0]):0})
 })
 const ids=listIds()
 if(tab===0)mapPage()
 else{
  const off=Math.min(Math.max(0,lineIndex-5),Math.max(0,ids.length-12))
  if(!ids.length)print(30,104,'The first page is still blank.',slate)
  ids.slice(off,off+12).forEach((id,j)=>{
   const y=81+j*18,i=off+j
   if(i===lineIndex)box(25,y,430,17,'#c2cebf')
   const label=tab===1?world.entries[id][1]:tab===2?world.items[id]:world.route.find(([f])=>f===id)[1]
   print(32,y+5,num(id%100),rust);print(55,y+5,id>100?world.annex[id%100]:floorName(id%100),slate)
   print(182,y+5,(tab===3?(has(id)?'✓  ':'>  '):'')+label,ink)
   if(wire[id])right(446,y+5,'REC',rust)
   rectHit(25,y,430,17,()=>{lineIndex=i;if(has(id))showNote(id,'book')})
  })
  right(448,303,ids.length?(lineIndex+1)+' / '+ids.length:'',slate)
 }
 button(291,324,'↑',rust,()=>key('w'))
 button(328,324,'↓',rust,()=>key('s'))
 rule(25,314,429,sky)
 print(28,324,'A D   Tabs     W S   Browse     E   Read',ink)
 right(450,324,num(state.found.length)+' / 53',rust)
}
function decision(){
 box(25,29,430,294,paper)
 print(44,49,'05.59  /  LAST TRANSMISSION',ink,2)
 paragraph(44,82,'The receiver clicks. The clerk is waiting. One copy can leave the building. What will it carry?',61)
 world.endings.forEach(([s],i)=>{
  const y=128+i*32,on=choice===i
  const locked=i===2&&!has(143)||i===3&&!has(133)
  box(43,y,394,27,on?pine:'#c4d1c3')
  print(55,y+10,locked?'?  '+(i===2?'Look behind the Foundation portrait on 43':'Try the pneumatic return on 33'):(on?'>  ':'   ')+s,on?cream:ink)
  rectHit(43,y,394,27,()=>{if(choice===i)key('e');else choice=i})
 })
 print(44,270,'W S  Choose     E  Review     M  Notebook',ink)
 button(44,296,'ESC  Leave the line open and keep exploring',rust,()=>key('escape'))
}
function draw(){
 if(!ready)return
 slots=[];box(0,0,480,352,ink)
 const t=performance.now()
 if(mode==='title')title()
 else if(mode==='lift')liftScreen()
 else if(mode==='ride')ride(t)
 else if(mode==='book')book()
 else if(mode==='note')note()
 else if(mode==='reader')cardReader()
 else if(mode==='film')microfilm()
 else if(mode==='code')pin()
 else if(mode==='decision')decision()
 else if(mode==='ending'){
  ctx.drawImage(images.dawn,0,0);box(10,12,280,326,ink)
  print(27,32,'DAWN    /    17 OCTOBER 1958',gold)
  print(27,59,world.endings[ending][1],cream,2)
  paragraph(27,98,world.endings[ending][2],41,paper,13)
  print(27,264,'ENDINGS   '+state.ends.length+' / 4',mint)
  button(27,292,'E   Return before transmission',gold,()=>key('e'))
  button(27,313,'ESC   Title',mint,()=>key('escape'))
 }else{
  if(mode!=='reset')showRoom(t)
  if(mode!=='play'){
   slots=[];ctx.globalAlpha=.65;box(0,0,480,352,ink);ctx.globalAlpha=1
  }
  if(mode==='confirm')modal(world.endings[choice][0],'The machine offers no receipt. The hearing clerk will act on the next instruction.\n\nSend this instruction?','E    Confirm transmission')
  if(mode==='intro')modal('16 OCTOBER 1958',"I'm Dr E. Vale. I came up from the soundproof laboratory under River Street to find 312 empty desks. The night porter left his hat on the bell.\n\nWASD / arrows to walk. E to use a nearby object. Follow the green door, then look for a gold mark. M opens my notebook. Q toggles sound.",'E    Enter Meridian')
  if(mode==='reset')modal('New investigation','Replace the current notebook and ending history on this device?','E    Start over')
  if(mode==='pause'){
   modal('After hours','WASD / arrows    Walk or browse\nE    Inspect or confirm      M    Field book\nQ    Sound '+(muted?'off':'on')+'\n\n'+(durable?'Your progress saves in this browser.':'Storage unavailable. Keep this tab open.'),'E    Resume')
   button(64,213,'J    Music '+(musicOff?'off':'on')+'    /    '+radio[currentStation()].name,rust,()=>key('j'))
   button(64,230,'N   Title screen',pine,()=>key('n'))
  }
 }
}
let panels={},lastKey=0
function key(c){
 if(!ready)return
 const before=mode,loc=room?.id
 press(c)
 if(loc!==room?.id)panels={}
 if(before!==mode||loc!==room?.id){pressed.clear();travel=[]}
 lastKey=performance.now();draw()
}
const aliases={ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d',Enter:'e',' ':'e',Backspace:'Backspace'}
document.addEventListener('keydown',e=>{
 const c=aliases[e.key]||e.key.toLowerCase()
 if(e.ctrlKey||e.metaKey||e.altKey||!(/^[wasdemnrqj0-9]$/.test(c)||['escape','Backspace'].includes(c)))return
 e.preventDefault()
 if(e.repeat)return
 if(dirs[c])pressed.add(c)
 key(c)
})
document.addEventListener('keyup',e=>pressed.delete(aliases[e.key]||e.key.toLowerCase()))
window.addEventListener('blur',()=>pressed.clear())
document.querySelectorAll('button').forEach(b=>b.onclick=()=>key(b.dataset.k))

// A click on an object walks to the closest reachable side. Stop before using
// the object if the player changes direction or opens a menu.
function approach(tx,ty,useIt){
 const queue=[[x,y,[]]],visited=new Set()
 for(const [u,v,path] of queue){
  const id=u*20+v
  if(visited.has(id))continue
  visited.add(id)
  if(Math.abs(tx-u)+Math.abs(ty-v)<=(useIt&&!room.points.some(([a,b,k])=>a===tx&&b===ty&&k==="exit")?1:0)){
   travel=path.concat(useIt?['e']:[])
   lastKey=0;return
  }
  for(const [c,[dx,dy]] of Object.entries(dirs)){
   if(passable(u+dx,v+dy))queue.push([u+dx,v+dy,path.concat(c)])
  }
 }
}
canvas.addEventListener('wheel',e=>{
 if(mode==='book'||mode==='lift'){
  e.preventDefault()
  key((e.deltaY>0)===(mode==='book')?'s':'w')
 }
},{passive:false})
canvas.addEventListener('click',e=>{
 if(!ready)return
 audioOn()
 const r=canvas.getBoundingClientRect(),u=(e.clientX-r.left)*480/r.width,v=(e.clientY-r.top)*352/r.height
 for(const s of slots.slice().reverse())if(u>=s.x&&u<s.x+s.w&&v>=s.y&&v<s.y+s.h){s.fn();draw();return}
 if(mode!=='play')return
 if(v>303){key('e');return}
 for(const [i,j,k] of room.points){
  const [a,b]=xy(i,j)
  const wall=room.walls.some(([l,m])=>i===l&&j===m)
  if(Math.abs(u-a-(wall?(i?10:-10):0))<19&&v<=b+9&&v>=b-(wall?95:k==='exit'?8:51)){
   approach(i,j,true);return
  }
 }
 const [a,b]=xy(0,0),i=Math.round((u-a)/50+(v-b)/25),j=Math.round((v-b)/25-(u-a)/50)
 if(passable(i,j))approach(i,j,false)
 else if(room.objs.some(([l,m])=>l===i&&m===j))approach(i,j,true)
})
function tick(){
 if(!ready||document.hidden)return
 music()
 const c=[...pressed].at(-1)
 if(performance.now()-lastKey>=pace){
  if(c&&['play','book','lift','decision'].includes(mode)){key(c);return}
  if(travel.length&&mode==='play'){
   const [next,...rest]=travel
   key(next)
   if(mode==='play')travel=rest
   return
  }
 }
 if(mode==='play'){ambience();draw()}
 else if(mode==='ride'||mode==='note'&&voice&&!voice.paused)draw()
}
Promise.all(Object.keys(images).map(async n=>{
 const img=new Image();img.src='data:image/png;base64,'+images[n]
 await img.decode();images[n]=img
})).then(()=>{ready=true;draw();setInterval(tick,32)}).catch(err=>{
 print(15,144,'File damaged. Please extract a fresh copy.',cream);console.error(err)
})
