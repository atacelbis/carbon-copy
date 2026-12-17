// Day Shift. An ordinary Thursday on one Meridian office floor, 08.15 to 17.45.
// Everyone follows a working routine. Work passes between people: dictation
// becomes a typed memo, then mail; a coding sheet becomes punched cards, a
// verified deck, a 704 run and a printout that may send its author back to work.
let day=null
const DAY_START=8*60+15,DAY_END=17*60+45
const dayClock=m=>num(Math.floor(m/60))+'.'+num(Math.floor(m%60))
const dayRand=()=>{day.seed=(Math.imul(day.seed,1664525)+1013904223)>>>0;return day.seed/4294967296}
const dPick=list=>list[Math.floor(dayRand()*list.length)]
const dBetween=(a,b)=>a+Math.floor(dayRand()*(b-a+1))
const DAY_SPEEDS=[1,4,12]

function dayRoster(){
 const p=world.day.places
 const staff=[]
 const add=(name,title,role,look,home,extra={})=>staff.push({name,title,role,look,home,...extra})
 ;[['Mr G. Pell','Payroll manager','suit_char'],['Mrs A. Kemp','Chief accountant','dress_grey'],
   ['Mr V. Hale','Sales manager','suit_brown'],['Mr F. Dorsey','Operations manager','suit_blue']]
  .forEach(([n,t,l],i)=>add(n,t,'manager',l,p.offices[i].seat,{office:p.offices[i]}))
 const typists=['Joan','Peggy','Doreen','Vera','Irene','Marion','Lois','Betty','Edna','Norma']
 const dresses=['dress_red','dress_blue','dress_green','dress_ochre','dress_plum']
 ;[0,1,3,4,6,8,9,11,13,14].forEach((s,i)=>add(typists[i],'Typist','typist',dresses[i%5],p.typists[s]))
 add('Miss H. Graves','Pool supervisor','supervisor','dress_grey',p.supervisor)
 add('Rita','Keypunch operator','keypunch','dress_blue',p.keypunch[0])
 add('June','Keypunch operator','keypunch','dress_ochre',p.keypunch[1])
 add('Sylvia','Verifier','verifier','dress_plum',p.verifier)
 ;[['Ruth Bell','dress_green'],['Leon Marsh','shirt_white'],['Saul Weiner','shirt_blue'],['Doris Kent','dress_red']]
  .forEach(([n,l],i)=>add(n,'Programmer','programmer',l,p.coders[i]))
 add('Walt Brennan','Console operator','operator','shirt_tan',p.console)
 add('Mabel Price','Tape librarian','librarian','dress_ochre',[2,3])
 add('Kenny Doyle','Office boy','messenger','shirt_blue',p.mail)
 add('Mrs F. Dunn','Tea trolley','tea','dress_grey',p.door)
 return staff.map((s,i)=>({...s,id:i,x:p.door[0],y:p.door[1],px:p.door[0],py:p.door[1],moved:0,
  away:true,plan:[],path:[],doing:'Not in yet',arrive:s.role==='tea'?99999:DAY_START+5+i%9*4+(i*7)%11,
  seated:false,flip:false,job:null}))
}
function startDay(){
 day={t:DAY_START,speed:0,seed:1958,last:performance.now(),log:[],sheets:[],punched:[],decks:[],prints:[],memos:[],
  mail:[],stats:{memos:0,delivered:0,cards:0,runs:0,bugs:0},jobs:0,blocked:new Set(world.day.blocked.map(([a,b])=>a+','+b))}
 day.staff=dayRoster()
 state={seen:[],found:[],ends:[],answers:{},prior:[]}
 room=world.day;[x,y]=room.start
 face='back';flip=false;action=move=null;travel=[];notice='';panels={}
 changed=performance.now();mode='play';pressed.clear()
 dayLog('The time clock starts at 08.15. The first staff arrive.')
}
function dayLog(s){day.log.unshift([dayClock(day.t),s]);day.log.length=Math.min(day.log.length,40)}
function dayOpen(a,b){return a>=0&&b>=0&&a<room.w&&b<room.h&&!day.blocked.has(a+','+b)}
function dayPath(p,to){
 const key=(a,b)=>a*64+b,goal=key(...to),seen=new Map([[key(p.x,p.y),null]]),q=[[p.x,p.y]]
 for(let i=0;i<q.length;i++){
  const [a,b]=q[i]
  if(key(a,b)===goal)break
  for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const c=a+dx,d=b+dy,k=key(c,d)
   if(seen.has(k)||!(dayOpen(c,d)||k===goal))continue
   seen.set(k,[a,b]);q.push([c,d])
  }
 }
 const path=[]
 for(let at=to;at&&seen.has(key(...at))&&key(...at)!==key(p.x,p.y);at=seen.get(key(...at)))path.unshift(at)
 return path
}
// A plan is a list of steps: walk somewhere, spend minutes on something, or act.
const dGo=(where,doing='Walking')=>({go:where,doing})
const dSpend=(minutes,doing,seated=false)=>({wait:minutes,doing,seated})
const dAct=fn=>({fn})
const dHome=p=>dGo(p.home,'Back to the desk')
// At the desk on routine work, so free to be called away.
function dFree(p){return !p.away&&!p.busy&&!p.memo&&p.x===p.home[0]&&p.y===p.home[1]&&(!p.plan.length||p.plan.length===1&&p.plan[0].wait!==undefined&&p.plan[0].seated)}
function workHours(){return day.t<12*60+30||day.t>=14*60}
function onLunch(p){return day.t>=12*60+30+(p.id%2)*45&&day.t<13*60+15+(p.id%2)*45}
function tea(){return day.t>=10*60+30&&day.t<10*60+45||day.t>=15*60+15&&day.t<15*60+30}

function decide(p){
 const P=world.day.places
 if(p.away)return
 if(day.t>=DAY_END-15+p.id%7*2){
  p.plan=[dGo(P.clock,'Going home'),dSpend(1,'Clocking out'),dGo(P.door,'Going home'),dAct(()=>{p.away=true;p.doing='Gone home'})];return
 }
 if(p.role!=='tea'&&onLunch(p)){
  p.plan=[dGo(P.door,'Off to lunch'),dAct(()=>{p.away=true;p.doing='At lunch'}),
   {until:13*60+15+(p.id%2)*45,doing:'At lunch'},dAct(()=>p.away=false),dHome(p)];return
 }
 if(tea()&&p.role!=='tea'&&dayRand()<.5){p.plan=[dSpend(dBetween(6,12),dPick(['Tea and a biscuit','Tea from the trolley','A cup of tea at the desk']),true)];return}
 if(dayRand()<.035&&!['operator','librarian','messenger','tea'].includes(p.role)){
  p.plan=[dGo(P.cooler,'Walking to the water cooler'),dSpend(dBetween(3,7),'Chatting at the water cooler'),dHome(p)];return
 }
 const sit=(m,list)=>{p.plan=[dSpend(m,dPick(list),true)]}
 switch(p.role){
 case 'manager':{
  const typist=day.t<17*60&&dayRand()<.35&&day.staff.find(s=>s.role==='typist'&&dFree(s))
  if(typist){
   typist.busy=true
   p.plan=[dSpend(16,'Dictating a memo to '+typist.name,true)]
   typist.plan=[dGo(p.office.visit,'Called in for dictation'),dSpend(14,'Taking shorthand for '+p.name),
    dAct(()=>{typist.memo=p;typist.busy=false}),dHome(typist)]
   dayLog(p.name+' calls '+typist.name+' in for dictation.')
  }else if(dayRand()<.12&&p.name==='Mr F. Dorsey'){
   p.plan=[dGo([22,12],'Walking to the programmers'),dSpend(6,'Asking after the payroll run'),dHome(p)]
  }else sit(dBetween(12,30),['Reading the morning reports','On the telephone','Signing correspondence','Checking the budget','Reading a memo','Marking up a contract'])
  break}
 case 'typist':
  if(p.memo){
   const from=p.memo;p.memo=null
   p.plan=[dSpend(dBetween(18,28),'Typing a memo for '+from.name+', with two carbons',true),
    dGo(world.day.places.trays.typing,'Taking the memo to the out-tray'),
    dAct(()=>{day.memos.push(from);day.stats.memos++;dayLog(p.name+' leaves a memo for '+from.name+' in the out-tray.')}),dHome(p)]
  }else sit(dBetween(15,30),['Typing invoices','Typing a stencil','Filing carbons','Typing a letter','Correcting a carbon with an eraser','Addressing envelopes'])
  break
 case 'supervisor':sit(dBetween(15,25),['Checking typed letters','Allocating the afternoon work','Counting the carbons','Reading a letter for errors']);break
 case 'programmer':{
  if(!p.job){p.job={id:++day.jobs,owner:p,pass:1,name:dPick(['PAYROLL','PENSION','STOCK','ROSTER','LEDGER','ROUTES','INVOICE','SALES'])+' '+dBetween(1,9)}}
  const j=p.job
  if(j.state==='printed'){
   const bug=dayRand()<(j.pass===1?.55:.25)
   if(bug){
    j.pass++;j.state=null;day.stats.bugs++
    p.plan=[dSpend(8,'Reading the printout for '+j.name,true),dSpend(dBetween(20,35),'Correcting the coding form. '+dPick(['A missing comma.','A wrong index.','An overflow in the loop.','The wrong tape unit.']),true)]
    dayLog(p.name+' finds a bug in '+j.name+'.')
   }else{
    day.stats.runs++
    p.plan=[dSpend(8,'Reading the printout for '+j.name,true),dSpend(10,j.name+' works. Writing it up',true)]
    dayLog(j.name+' runs clean for '+p.name+' on pass '+j.pass+'.');p.job=null
   }
  }else if(!j.state&&day.t<17*60){
   p.plan=[dSpend(j.pass===1?dBetween(45,80):dBetween(10,20),'Writing FORTRAN on a coding form for '+j.name,true),
    dGo(world.day.places.trays.keypunch,'Taking the coding form to keypunch'),
    dAct(()=>{j.state='punch';day.sheets.push(j)}),dHome(p)]
  }else sit(dBetween(15,25),!j.state?['Tidying the desk','Drafting tomorrow\'s coding forms']:j.state==='punch'?['Waiting for the cards','Desk-checking the coding form']:
   ['Waiting for the run','Drafting the next program','Reading the FORTRAN manual'])
  break}
 case 'keypunch':
  if(day.sheets.length){
   const j=day.sheets.shift()
   p.plan=[dSpend(dBetween(15,25),'Punching '+j.name+' on the 026 keypunch',true),
    dAct(()=>{day.stats.cards+=dBetween(40,180);day.punched.push(j)})]
  }else sit(10,['Waiting for coding forms','Punching a payroll batch','Reloading the card hopper'])
  break
 case 'verifier':
  if(day.punched.length){
   const j=day.punched.shift()
   if(dayRand()<.12){
    p.plan=[dSpend(12,'Verifying '+j.name+'. A notch shows a mispunch',true),dAct(()=>{day.sheets.push(j)})]
    dayLog(p.name+' finds a mispunched card in '+j.name+' and sends it back.')
   }else p.plan=[dSpend(dBetween(8,14),'Verifying '+j.name+' on the 056',true),
    dGo(world.day.places.trays.console,'Taking the deck to the machine room'),dAct(()=>day.decks.push(j)),dHome(p)]
  }else sit(10,['Waiting for decks','Verifying a payroll batch'])
  break
 case 'operator':
  if(day.decks.length){
   const j=day.decks.shift(),lib=day.staff.find(s=>s.role==='librarian')
   const unit=dBetween(0,4),reel=dPick(['PAY-1','PEN-1','LED-4','RS-3','DSP-6','TM-58'])
   lib.mounted=false
   lib.plan=[dGo(world.day.places.tapes[unit],'Fetching reel '+reel),dSpend(3,'Mounting '+reel+' on unit '+(unit+1)),dAct(()=>lib.mounted=true),dHome(lib)]
   p.plan=[dSpend(4,'Reading the run sheet for '+j.name,true),{wait:2,doing:'Waiting for the tape librarian',hold:()=>lib.mounted},
    dAct(()=>{day.running=j}),dSpend(dBetween(8,16),'Running '+j.name+' on the 704',true),dAct(()=>day.running=null),
    dGo(world.day.places.printer,'Collecting the printout'),dSpend(3,'Bursting and folding the printout'),
    dAct(()=>{j.state='output';day.prints.push(j)}),dHome(p)]
   dayLog('Walt loads '+j.name+' on the 704.')
  }else sit(12,['Watching the console lights','Logging the last run','Cleaning the tape heads','Running a payroll batch'])
  break
 case 'librarian':sit(12,['Labelling reels','Checking the tape register','Rewinding scratch tapes']);break
 case 'messenger':{
  const P=world.day.places
  const round=[9*60+30,11*60,14*60,16*60,17*60].find(m=>day.t>=m&&!p['round'+m])
  if(day.prints.length){
   const j=day.prints.shift(),[a,b]=j.owner.home
   p.plan=[dGo(P.printer,'Collecting printouts'),dGo([a-1,b],'Taking the printout to '+j.owner.name),
    dAct(()=>{j.state='printed';const o=j.owner;if(!o.away&&o.plan.length===1&&o.plan[0].wait!==undefined)o.plan=[];day.stats.delivered++}),dGo(P.mail,'Back to the mail desk')]
  }else if(round&&day.memos.length){
   p['round'+round]=1
   const stops=[...new Set(day.memos.splice(0))]
   p.plan=[dGo(P.trays.typing,'Collecting the out-tray'),
    ...stops.flatMap(m=>[dGo(m.office.visit,'Delivering a memo to '+m.name),dAct(()=>{day.stats.delivered++})]),
    dGo(P.mail,'Back to the mail desk')]
   dayLog('Kenny starts a mail round with '+stops.length+' memo'+(stops.length>1?'s':'')+'.')
  }else sit(10,['Sorting the internal mail','Folding interoffice envelopes','Reading the sports page'])
  break}
 case 'tea':break
 }
}
function teaRound(){
 const p=day.staff.find(s=>s.role==='tea'),P=world.day.places
 for(const start of [10*60+28,15*60+13]){
  if(day.t>=start&&!p['tea'+start]){
   p['tea'+start]=1;p.away=false;p.x=p.px=P.door[0];p.y=p.py=P.door[1]
   p.plan=[dGo([12,11],'Pushing the tea trolley'),dSpend(4,'Pouring tea for the typing pool'),dGo([22,12],'Pushing the tea trolley'),
    dSpend(3,'Tea for the programmers'),dGo([13,5],'Tea for the offices'),dSpend(3,'Tea for the managers'),
    dGo([3,7],'Tea for the machine room'),dSpend(3,'Tea for the machine room'),dGo(P.door,'Taking the trolley back'),
    dAct(()=>{p.away=true;p.doing='In the canteen'})]
   dayLog('Mrs Dunn brings the tea trolley round.')
  }
 }
}
// Returns true when the person did something that takes no time, so the caller
// can carry on in the same tick. Walking takes 0.12 minutes per tile.
function stepPerson(p){
 const P=world.day.places
 if(p.away&&p.arrive<=day.t&&!p.plan.length&&p.role!=='tea'&&!p.arrived){
  p.arrived=true;p.away=false
  p.plan=[dGo(P.clock,'Clocking in'),dSpend(1,'Punching the time card'),dHome(p)];return true
 }
 if(!p.plan.length&&!p.away){decide(p);return p.plan.length>0}
 const s=p.plan[0]
 if(!s)return false
 p.doing=s.doing||p.doing
 if(s.fn){p.plan.shift();s.fn();return true}
 if(s.until!==undefined){if(day.t>=s.until){p.plan.shift();return true}return false}
 if(s.wait!==undefined){
  s.end??=day.t+s.wait
  p.seated=s.seated&&p.x===p.home[0]&&p.y===p.home[1]
  if(day.t>=s.end&&(!s.hold||s.hold())){p.plan.shift();return true}
  return false
 }
 if(s.go){
  p.seated=false
  if(p.x===s.go[0]&&p.y===s.go[1]){p.plan.shift();p.path=[];return true}
  if(!p.path.length)p.path=dayPath(p,s.go)
  if(!p.path.length){p.plan.shift();return true}
  p.stepAt??=day.t
  if(day.t<p.stepAt)return false
  const [a,b]=p.path.shift()
  p.px=p.x;p.py=p.y;p.flip=a-b<p.x-p.y
  p.x=a;p.y=b;p.moved=performance.now();p.stepAt+=.12
  if(p.stepAt<day.t-1)p.stepAt=day.t-1
  return true
 }
 return false
}
function daySim(now){
 const dt=Math.min(250,now-day.last);day.last=now
 if(mode!=='play'||day.over)return
 day.t+=dt*DAY_SPEEDS[day.speed]/1100
 teaRound()
 for(const p of day.staff)for(let k=0;k<40&&stepPerson(p);k++);
 if(day.t>=DAY_END&&day.staff.every(p=>p.away)){day.over=true;dayLog('The floor is empty. The day shift is over. Press Esc for the title screen.')}
}
function dayNear(){
 return day.staff.filter(p=>!p.away&&Math.abs(p.x-x)+Math.abs(p.y-y)<=1)
  .sort((a,b)=>Math.abs(a.x-x)+Math.abs(a.y-y)-Math.abs(b.x-x)-Math.abs(b.y-y))[0]
}
function dayUse(){
 const p=dayNear()
 if(p)inform(p.name+', '+p.title.toLowerCase()+'. '+p.doing+'.')
 else inform('Walk up to someone and press E to see what they are doing.')
}
function dayPeople(t){
 return day.staff.filter(p=>!p.away).map(p=>[p.x,p.y,'npc',p])
}
function drawPerson(p,t){
 const pace=still?0:Math.max(0,1-(t-p.moved)/(330/DAY_SPEEDS[day.speed]))
 const [u0,v0]=xy(p.px,p.py),[u1,v1]=xy(p.x,p.y)
 const u=Math.round(u1+(u0-u1)*pace),v=Math.round(v1+(v0-v1)*pace)
 const img=images['day_'+p.look+(p.flip?'_L':'')]
 if(p.seated){
  // Seated: show the head and shoulders above the chair back.
  ctx.drawImage(img,0,0,50,72,u-25,v-85,50,72)
 }else{
  box(u-6,v-2,12,4,'rgba(29,38,53,.35)')
  ctx.drawImage(img,u-25,v-93-(pace>.5?1:0))
 }
}
function dayHud(t){
 box(0,0,480,24,steel);box(0,0,43,24,'#629681')
 center(22,5,'12',ink,2)
 print(53,8,'DAY SHIFT   /   THURSDAY 16 OCTOBER 1958',cream)
 right(468,8,dayClock(day.t)+'   '+['1X','4X','12X'][day.speed],gold)
 const s=day.stats
 box(0,303,480,49,steel);rule(0,303,480,slate)
 const near=dayNear()
 print(12,311,t<until&&notice?notice:near?hint('E  /  ')+near.name+'   '+near.doing:day.log[0]?day.log[0][0]+'  '+day.log[0][1]:'',gold)
 print(12,327,'MEMOS '+s.memos+'   DELIVERED '+s.delivered+'   CARDS '+s.cards+'   RUNS '+s.runs+'   BUGS '+s.bugs,paper)
 button(380,327,'R  Speed',mint,()=>key('r'))
 button(442,327,'ESC',mint,()=>key('escape'))
}
