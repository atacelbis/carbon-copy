// Floor 22: the engine. Pure state in, state out. No DOM here, so it runs in
// Node for tests and in the browser for play.
//
// Each person has:
//   state  energy, val (mood valence), anger, bore. These give today's mood.
//   feel   hidden feelings toward you: liking respect trust gratitude
//          resentment disgust fear. Their personal weights rank them, and the
//          ranking decides how they treat you. You never see the numbers.
//   ties   the same feelings toward each other person.
//   mem    memories of what you did, first or second hand. Memories travel by
//          gossip, get exaggerated or garbled on the way, and change whoever
//          hears them.
//   plans  schemes they run without telling you: stealing credit, running you
//          down upstairs, praising you, resigning, proposing an alliance.
(function(root){
const N=root.F22NPCS||require('./npcs.js')
const W=root.F22WORLD||require('./world.js')

const FEELS=['liking','respect','trust','gratitude','resentment','disgust','fear']
const BASE={liking:30,respect:30,trust:20,gratitude:0,resentment:0,disgust:0,fear:0}
const OUTS=['furious','offended','cool','neutral','pleased','delighted']
const OFFICE=['pruitt','hensley','dee','margaret','frank','ruth','arthur','teddy']
const PITCHERS=['pruitt','hensley','teddy','frank','ruth','arthur']

// What a memory does to whoever holds it, by their relation to its target.
// target: the person you did it to. friend: likes the target. rival: dislikes
// the target. other: everyone else.
const KINDS={
 kind:{target:{liking:4,trust:2},friend:{liking:2},rival:{resentment:2,liking:-1},other:{liking:1}},
 rude:{target:{resentment:6,liking:-5},friend:{resentment:3,liking:-2},rival:{liking:2},other:{respect:-1,liking:-1}},
 praised:{target:{liking:3,gratitude:3},friend:{liking:1},rival:{resentment:4},other:{}},
 flattered:{target:{liking:2},friend:{},rival:{disgust:2},other:{disgust:1,respect:-1}},
 badmouthed:{target:{resentment:9,disgust:4,trust:-6},friend:{resentment:3,trust:-3},rival:{liking:3,trust:1},other:{trust:-3}},
 credit_taken:{target:{resentment:10,disgust:6},friend:{resentment:4},rival:{liking:2},other:{respect:-2,disgust:2}},
 credit_given:{target:{gratitude:8,liking:6},friend:{liking:3},rival:{resentment:4},other:{respect:2}},
 sided:{target:{resentment:7,trust:-4},friend:{resentment:3},rival:{liking:3},other:{}},
 helped:{target:{gratitude:6,liking:3},friend:{liking:2},rival:{},other:{respect:1}},
 lied:{target:{trust:-8,disgust:4},friend:{trust:-3},rival:{},other:{trust:-2}},
 betrayed:{target:{resentment:15,disgust:8,trust:-15},friend:{resentment:5,trust:-4},rival:{liking:1},other:{trust:-3}},
 late:{other:{respect:-2}},
 drunk:{other:{respect:-2}},
 blamed:{other:{respect:-3}}
}

// --- small helpers ---------------------------------------------------------
function rand(G){let s=G.seed>>>0;s^=s<<13;s>>>=0;s^=s>>>17;s^=s<<5;s>>>=0;G.seed=s||1;return s/4294967296}
const pick=(G,a)=>a[Math.floor(rand(G)*a.length)]
const clamp=(v,a=0,b=100)=>Math.max(a,Math.min(b,v))
const hash=n=>{n=(n^61)^(n>>>16);n=n+(n<<3);n=n^(n>>>4);n=Math.imul(n,0x27d4eb2d);return (n^(n>>>15))>>>0}
const fmt=(s,v)=>s.replace(/\{(\w+)\}/g,(m,k)=>v[k]!=null?v[k]:m)
const short=id=>N.NPCS[id].short
const cap=s=>s[0].toUpperCase()+s.slice(1)
const floorName=f=>f==='G'||f==='1'?'the lobby':f==='6'?'the sixth floor':f==='20'?'floor 20, the computer':'floor '+f
const surname=id=>N.NPCS[id].name.split(' ').pop()
const clock=t=>{t=((t%1440)+1440)%1440;const h=Math.floor(t/60),m=t%60,h12=h%12||12;return h12+'.'+String(m).padStart(2,'0')+(h<12?' am':' pm')}
const phase=t=>t<660?'morning':t<1020?'day':t<1260?'evening':'night'
// Every line gets a number, so the page can tell what's new since your last choice.
function say(G,text,who=null){G.logN=(G.logN||0)+1;G.log.push({who,text,t:G.t,n:G.logN});if(G.log.length>120)G.log.splice(0,G.log.length-100)}
const narr=(G,text)=>say(G,text,null)

function dateText(G){
 const d=new Date(W.START.year,W.START.month,W.START.date+G.day)
 return W.DAYS[G.weekday]+' '+d.getDate()+' '+['January','February','March','April','May','June','July','August','September','October','November','December'][d.getMonth()]+' '+d.getFullYear()
}
function vars(G,id){
 const v={acct:G.week.acct,client:G.week.client||'the client',name:'Hale'}
 const h=G.results.horses;v.horse=h?h.opp:'Plumb Line'
 const d=id&&N.NPCS[id];if(d&&d.team&&G.results[d.team])v.opp=G.results[d.team].opp
 if(d&&d.team)v.T=W.TEAMS[d.team].name
 return v
}

// --- people ----------------------------------------------------------------
function change(n,fx,scale=1){
 for(const k in fx){
  const v=fx[k]*scale
  if(FEELS.includes(k))n.feel[k]=clamp(n.feel[k]+v)
  else if(k==='val')n.val=clamp(n.val+v,-100,100)
  else if(k==='energy'||k==='anger'||k==='bore')n[k]=clamp(n[k]+v)
 }
}
function changeTie(n,other,fx,scale=1){const t=n.ties[other];if(!t)return;for(const k in fx)if(FEELS.includes(k))t[k]=clamp(t[k]+fx[k]*scale)}
function changeYou(G,fx,why){
 const y=G.you
 if(fx.money&&G.today)G.today.ledger.push([why||'Sundries',fx.money])
 for(const k in fx){
  if(k==='money')y.money=Math.round((y.money+fx[k])*100)/100
  else if(k in y)y[k]=clamp(y[k]+fx[k])
 }
}
function score(f,w){let s=0;for(const k of FEELS)s+=(f[k]||0)*(w[k]||0);return s}
// How someone stands toward you (or toward another person). 0 is where they started.
function attitude(G,n,to='you'){
 const w=N.NPCS[n.id].weights
 return Math.round(score(to==='you'?n.feel:n.ties[to],w)-score(BASE,w))
}
const bucket=a=>a>35?'warm':a<-60?'hostile':a<-20?'cold':'neutral'
// The feeling that rules how they treat you today, by their own ranking.
function dominant(G,n){
 const w=N.NPCS[n.id].weights;let best=null,top=0
 for(const k of FEELS){
  const v=n.feel[k],need=w[k]<0?30:45
  if(v<need)continue
  const s=v*Math.abs(w[k]||0)
  if(s>top){top=s;best=k}
 }
 return best
}
function mood(n){
 if(n.anger>=60)return 'angry'
 if(n.val<=-35)return 'sad'
 if(n.anger>=35)return 'irritable'
 if(n.energy<20)return 'exhausted'
 if(n.val>=60)return 'elated'
 if(n.energy<38)return 'tired'
 if(n.val>=25)return 'happy'
 if(n.bore>=45)return 'bored'
 return 'content'
}
// The mood they let you see. Proud or guarded people show a calm face.
function surface(G,n){
 const m=mood(n),d=N.NPCS[n.id]
 if(m==='content'||m==='happy'||m==='elated')return m
 const roll=hash(G.day*977+OFFICE.indexOf(n.id)*131+7)%100
 return roll<d.traits.mask*100*(1-n.feel.trust/130)*.85?'content':m
}

// --- memory and gossip -----------------------------------------------------
function roleOf(n,target){
 if(!target)return 'other'
 if(n.id===target)return 'target'
 const t=n.ties[target];if(!t)return 'other'
 if(N.NPCS[n.id].rivals.includes(target)||t.resentment+t.disgust>45)return 'rival'
 if(t.liking>=50)return 'friend'
 return 'other'
}
function applyMem(G,n,m,scale){
 const k=KINDS[m.kind];if(!k)return
 const role=roleOf(n,m.target),fx=k[role]||k.other||{}
 let s=m.w*scale
 if(m.kind==='drunk'&&N.NPCS[n.id].traits.drinker>.6)change(n,{liking:2},s)
 else change(n,fx,s)
 if(m.kind==='late'&&(n.id==='pruitt'||n.id==='margaret'))change(n,{respect:-2},s)
 // Hearing you ran them down: they may come and have it out.
 if(m.kind==='badmouthed'&&role==='target'&&n.feel.resentment>30&&!G.approach.some(a=>a.id===n.id&&a.kind==='confront'))
  G.approach.push({id:n.id,kind:'confront',day:G.day})
}
// Make a memory of what you just did. The target remembers; anyone in the
// room sees it and takes their own view at once.
function record(G,kind,target,w=1,witnessOnly=false){
 const m={id:++G.memId,kind,target,w,day:G.day,hops:0}
 if(target&&!witnessOnly){const t=G.npcs[target];t.mem.push({...m});trim(t)}
 for(const id in G.npcs){
  const n=G.npcs[id]
  if(id===target||n.loc!==G.place||n.loc==='gone')continue
  n.mem.push({...m,seen:true});trim(n);applyMem(G,n,m,.8)
 }
 return m
}
function trim(n){if(n.mem.length>40)n.mem.splice(0,n.mem.length-40)}
// Once an hour, people sharing a room talk about you.
function gossip(G){
 const rooms={}
 for(const id in G.npcs){const n=G.npcs[id];if(n.loc!=='gone'&&!W.PLACES[n.loc].lift)(rooms[n.loc]=rooms[n.loc]||[]).push(n)}
 for(const r in rooms){
  const ppl=rooms[r];if(ppl.length<2)continue
  for(const s of ppl){
   if(rand(G)>N.NPCS[s.id].traits.gossip*.5)continue
   const l=pick(G,ppl.filter(p=>p!==s))
   const have=new Set(l.mem.map(m=>m.id))
   const fresh=s.mem.filter(m=>!have.has(m.id)&&G.day-m.day<6)
   if(!fresh.length)continue
   fresh.sort((a,b)=>Math.abs(b.w)-Math.abs(a.w))
   transmit(G,s,l,fresh[0])
  }
 }
}
function transmit(G,s,l,m){
 const trust=(l.ties[s.id]?l.ties[s.id].trust:30)/100,fk=N.NPCS[s.id].traits.fickle
 let w=m.w,note=''
 if(rand(G)<fk*.3){w=w*1.5;note=' (exaggerated)'}
 if(rand(G)<fk*.08){w=-w;note=' (garbled)'}
 const copy={...m,w,hops:(m.hops||0)+1,via:s.id,seen:false}
 l.mem.push(copy);trim(l)
 applyMem(G,l,copy,.3+trust*.5)
 G.hidden.push(`${G.day}/${clock(G.t)}: ${short(s.id)} told ${short(l.id)} about ${m.kind}${m.target?' ('+short(m.target)+')':''}${note}`)
}

// --- time ------------------------------------------------------------------
function buildSchedules(G){
 for(const id in G.npcs){
  const n=G.npcs[id],d=N.NPCS[id],j=d.traits.fickle*25+(n.energy<40?15:0)
  n.sched=W.SCHEDULE[id].map(([t,p],i)=>[Math.round(t+(i===0?rand(G)*j:(rand(G)-.5)*j*.6)),p]).sort((a,b)=>a[0]-b[0])
 }
}
function where(G,id){
 const n=G.npcs[id]
 if(n.absent||G.flags['left_'+id]||G.weekday>4)return 'gone'
 if(n.away&&G.t<n.away)return n.awayTo
 let loc='gone'
 for(const [t,p] of n.sched){
  if(G.t<t)break
  const [pl,days]=p.split('@')
  if(days&&!days.includes(String(G.weekday)))continue
  loc=pl
 }
 if(G.weekday===4&&G.t>=900&&G.t<945&&PITCHERS.includes(id)&&loc!=='gone'&&!G.week.pitched)loc='conf'
 return loc
}
function placeAll(G){
 for(const id in G.npcs){
  const n=G.npcs[id],was=n.loc
  n.loc=where(G,id)
  // Disgust makes people leave when you walk in.
  if(n.loc===G.place&&was!==G.place&&!G.talk&&dominant(G,n)==='disgust'&&n.loc!=='lift_las'&&n.loc!=='conf'){
   n.away=G.t+30;n.awayTo=W.PLACES[n.loc].floor===22?'recep22':'pantry'
   if(n.awayTo===G.place)n.awayTo='gone'
   n.loc=n.awayTo
   narr(G,`${short(id)} sees you come in, and finds a reason to be elsewhere.`)
  }
 }
}
function pass(G,m){
 const end=G.t+m,day=G.day
 while(G.t<end&&G.day===day&&G.mode==='play'){
  const step=Math.min(15,end-G.t),before=G.t
  G.t+=step
  G.you.energy=clamp(G.you.energy-step*(G.t>1320?.1:.045))
  for(const id in G.npcs){
   const n=G.npcs[id]
   n.energy=clamp(n.energy-step*.03)
   n.anger=clamp(n.anger-step*.07)
   if(n.loc!=='gone')n.bore=clamp(n.bore+step*.05)
  }
  if(Math.floor(before/60)!==Math.floor(G.t/60))hourly(G)
  placeAll(G)
  timed(G,before)
 }
}
function hourly(G){
 gossip(G)
 // Out of your sight, people rub along or rub each other up the wrong way.
 const here=OFFICE.filter(id=>G.npcs[id].loc!=='gone')
 if(here.length>1&&rand(G)<.3){
  const a=pick(G,here),b=pick(G,here.filter(x=>x!==a)),good=rand(G)<.6
  changeTie(G.npcs[a],b,good?{liking:2}:{resentment:3});changeTie(G.npcs[b],a,good?{liking:2}:{resentment:3})
 }
}
function timed(G,before){
 const y=G.you,wd=G.weekday<5
 // The pitch, Friday at three.
 if(wd&&G.weekday===4&&!G.week.pitched){
  if(G.t>=900&&G.t<945&&G.place==='conf'&&!G.talk)pitchStart(G)
  else if(G.t>=945)pitchAbsent(G)
 }
 if(G.t>=1560&&G.mode==='play'){ // half past two in the morning
  narr(G,'You wake with a start on the last IRT, at 242nd Street. It is a long way back.')
  y.stress=clamp(y.stress+15);y.home=clamp(y.home-10)
  goToBed(G,true)
 }
}
function arriveCheck(G){
 const P=W.PLACES[G.place]
 if(P.area==='agency'&&G.weekday<5&&!G.flags['arrived'+G.day]){
  G.flags['arrived'+G.day]=true
  const notes=G.events.filter(e=>e.public==='office')
  for(const e of notes)narr(G,'On the board by the switchboard: '+e.text)
  if(G.t>570&&G.flags.cover!==G.day){
   // Late. Mrs Ashby and Dee notice, and so, eventually, does everyone.
   for(const id of ['margaret','dee']){const n=G.npcs[id];if(n.loc!=='gone'){const m={id:++G.memId,kind:'late',target:null,w:G.t>630?2:1,day:G.day};n.mem.push(m);applyMem(G,n,m,1)}}
  }
 }
 if(P.area==='ardmore'&&!G.flags['home'+G.day]&&G.t>960){G.flags['home'+G.day]=true;G.you.homeAt=G.t}
 if(G.place==='lift_las'&&G.npcs.lou.loc==='lift_las')louRide(G)
 const ap=G.approach.find(a=>G.npcs[a.id].loc===G.place)
 if(ap&&!G.talk){G.approach.splice(G.approach.indexOf(ap),1);startTalk(G,ap.id,ap)}
}
function louRide(G){
 if(G.flags.lou_informant==null||G.flags['louhint'+G.day]>=2)return
 const p=G.plans.find(p=>!p.done&&!p.seen&&p.knownBy.includes('lou'))
 if(!p)return
 G.flags['louhint'+G.day]=(G.flags['louhint'+G.day]||0)+1
 p.seen=true
 say(G,hintText(p,'lou'),'lou')
}

// --- days ------------------------------------------------------------------
function newGame(seed){
 const G={v:1,seed:(seed>>>0)||20101958,day:0,weekday:0,t:420,place:'apt',mode:'play',
  liftAt:{lift_ard:'6',lift_las:'G'},
  you:{energy:85,stress:20,home:60,money:42,paper:-1,coffee:0,drinks:0,hangover:0,homeAt:1080,wins:0,losses:0},
  npcs:{},flags:{},log:[],talk:null,approach:[],plans:[],events:[],results:{},
  week:{n:0,acct:W.ACCOUNTS[0][0],client:W.ACCOUNTS[0][1],copy:0,art:0,contrib:{},pitched:false,result:null},
  hidden:[],memId:0,history:[]}
 for(const id in N.NPCS){
  const d=N.NPCS[id],ties={}
  for(const o in N.NPCS)if(o!==id){
   const t={...BASE,liking:40,respect:40,trust:30}
   if(d.rivals.includes(o))Object.assign(t,{resentment:30,liking:25,trust:15})
   if(d.allies.includes(o))Object.assign(t,{liking:60,trust:55})
   ties[o]=t
  }
  G.npcs[id]={id,loc:'gone',energy:80,val:d.baseVal,anger:0,bore:10,feel:{...BASE,...d.start},ties,mem:[],
   conv:0,absent:false,met:false,gloom:0,favorDay:-1,done:{},away:0,awayTo:null,sched:null,why:null}
 }
 startDay(G)
 return G
}
function startDay(G){
 G.weekday=G.day%7
 G.t=420;G.place='apt';G.liftAt.lift_ard='6';G.talk=null
 G.you.coffee=0;G.you.paper=-1
 G.flags.no_coffee=false
 const y0=G.you
 G.today={day:G.day,money:y0.money,energy:y0.energy,stress:y0.stress,home:y0.home,copy:G.week.copy,art:G.week.art,ledger:[],talks:{}}
 if(G.you.hangover){G.you.energy=clamp(G.you.energy-20);G.you.hangover=0}
 for(const id in G.npcs){const n=G.npcs[id];n.absent=false;n.away=0;n.why=null;n.favorDay=-1}
 G.results={};G.events=[]
 for(const k in W.TEAMS){
  const T=W.TEAMS[k]
  if(!T.days.includes(G.weekday))continue
  const r={res:rand(G)<.5?'win':'loss',opp:pick(G,T.opps)};G.results[k]=r
  for(const f of T.fans)change(G.npcs[f],k==='horses'?(r.res==='win'?{val:30}:{val:-20,anger:10}):(r.res==='win'?{val:22}:{val:-22}))
 }
 const pool=W.EVENTS.filter(e=>e.w>0),count=1+Math.floor(rand(G)*3),used=new Set()
 if(G.weekday===4)applyEvent(G,W.EVENTS.find(e=>e.id==='payday'))
 for(let i=0;i<count;i++){
  let tot=pool.reduce((s,e)=>s+(used.has(e.id)?0:e.w),0),r=rand(G)*tot
  for(const e of pool){if(used.has(e.id))continue;r-=e.w;if(r<=0){used.add(e.id);applyEvent(G,e);break}}
 }
 if(G.week.calc!=null&&G.week.calc<G.day&&!G.week.calcDone){G.week.calcDone=true;G.week.copy=clamp(G.week.copy+15);G.morning=(G.morning||[]).concat(['The 704 printout for '+G.week.acct+' is on your desk: four inches of fanfold, and the frame checks out.'])}
 consequences(G)
 buildSchedules(G)
 planDay(G)
 placeAll(G)
 G.approach=G.approach.filter(a=>G.day-a.day<3)
 narr(G,dateText(G)+'. '+clock(G.t)+'.')
 if(G.morning){for(const m of G.morning)narr(G,m);G.morning=null}
 if(G.day===0)narr(G,'Your first week as a project architect with an office of your own at Pruitt, Hensley & Dane, Architects, 112 East 46th Street. This week\'s job is '+G.week.acct+'. The client presentation is Friday at three, on 22. The IBM 704 on 20 will check your structural sums overnight.')
}
// Choices come back the next morning.
function consequences(G){
 const F=G.flags,yday=G.day-1
 if(F.teddy_confess===yday||(G.weekday===0&&F.teddy_confess===G.day-3)){
  change(G.npcs.teddy,{val:15});changeTie(G.npcs.pruitt,'teddy',{respect:8})
  change(G.npcs.hensley,{resentment:12,anger:25});record(G,'sided','hensley',1,true)
  G.hidden.push(G.day+': Teddy confessed to Pruitt, and told Roy it was your idea')
 }
 if(F.bad_advice===yday){change(G.npcs.teddy,{val:-35,liking:-6});G.npcs.teddy.why='called Betsy nine times. Her father answered the ninth'}
 if(F.covered_teddy!=null&&!F.covered_found&&rand(G)<.2){F.covered_found=G.day;change(G.npcs.pruitt,{respect:-10,trust:-10});G.hidden.push(G.day+': Pruitt found your initials on the bad figures')}
 if(F.five_spot!=null&&G.weekday===4&&!F.five_spot_went&&!F.five_spot_missed){F.five_spot_missed=true;change(G.npcs.arthur,{resentment:8,liking:-6,val:-10})}
 if(F.keep_arthur!=null&&!F.keep_arthur_ok){F.keep_arthur_ok=true;const p=G.plans.find(p=>p.owner==='arthur'&&p.type==='resign'&&!p.done);if(p)p.cancel=true}
 if(F.dee_writes!=null&&G.weekday===0&&G.day>F.dee_writes){G.week.copy=clamp(G.week.copy+8)}
}
function applyEvent(G,e){
 const ev={id:e.id,text:e.text,public:e.public,hidden:!!e.hidden}
 if(e.feud){
  const a=pick(G,OFFICE),b=pick(G,OFFICE.filter(x=>x!==a))
  for(const [x,y] of [[a,b],[b,a]]){changeTie(G.npcs[x],y,{resentment:15,liking:-10});change(G.npcs[x],{anger:20})}
  ev.who=[a,b]
  G.hidden.push(`${G.day}: ${short(a)} and ${short(b)} had words`)
  if(rand(G)<.45)G.approach.push({id:a,kind:'take_sides',other:b,day:G.day})
 }
 for(const [who,fx] of e.fx||[]){
  let ids=who==='all'?Object.keys(G.npcs):who==='office'?OFFICE:who==='random'?[pick(G,OFFICE.concat(['lou','hattie']))]:[who]
  if(who==='you'){changeYou(G,fx,e.id==='payday'?'Pay envelope':'');continue}
  for(const id of ids){
   const n=G.npcs[id]
   if(fx.absent)n.absent=true
   change(n,fx)
   if(e.why){n.why=pick(G,e.why);ev.who=[id];G.hidden.push(`${G.day}: ${short(id)} ${n.why}`)}
  }
 }
 if(e.flag)G.flags[e.flag]=true
 G.events.push(ev)
}
function goToBed(G,collapsed=false){
 const y=G.you,t=G.t
 // Overnight, everyone settles, and some people change their minds.
 for(const id in G.npcs){
  const n=G.npcs[id],d=N.NPCS[id]
  n.anger*=.3;n.val=Math.round(n.val+(d.baseVal-n.val)*.5);n.bore=15
  n.energy=clamp(70+rand(G)*25)
  if(n.val<-10)n.gloom++;else n.gloom=Math.max(0,n.gloom-1)
  for(const k of FEELS)n.feel[k]=clamp(n.feel[k]+((d.start[k]!=null?d.start[k]:BASE[k])-n.feel[k])*.03)
  if(rand(G)<d.traits.fickle*.6){
   const k=pick(G,['liking','respect','trust']),dv=Math.round((rand(G)-.5)*24*d.traits.fickle)
   n.feel[k]=clamp(n.feel[k]+dv)
   G.hidden.push(`${G.day} night: ${short(id)} reconsidered ${k} (${dv>0?'+':''}${dv})`)
  }
  const mine=n.mem.filter(m=>G.day-m.day<3&&m.kind!=='late')
  if(mine.length&&rand(G)<d.traits.fickle*.2){
   const m=pick(G,mine);const flip={...m,w:-m.w*.5,id:++G.memId}
   applyMem(G,n,flip,.6)
   G.hidden.push(`${G.day} night: ${short(id)} saw ${m.kind} in a different light`)
  }
 }
 const bed=t<420?t+1440:t
 const hours=(1860-bed)/60
 y.energy=clamp(25+hours*9-(collapsed?20:0))
 if(y.drinks>=3)y.hangover=1
 y.drinks=0
 const homeAt=y.homeAt,drank=y.hangover
 y.home=clamp(y.home-3+(y.homeAt<1110?6:y.homeAt<1260?0:-8)+(bed<1290?3:bed>1380?-4:0))
 y.stress=clamp(y.stress-8-y.home/12)
 y.homeAt=1440
 if(G.weekday===4)changeYou(G,{money:-22},'Rent for 6C, weekly')
 G.night=nightSummary(G,{collapsed,bed,homeAt,drank})
 G.mode='night';G.talk=null
}
// The evening ledger: what the day cost, who you talked to, how you're holding up.
function nightSummary(G,o){
 const T=G.today||{ledger:[],talks:{},money:G.you.money,energy:G.you.energy,stress:G.you.stress,home:G.you.home,copy:G.week.copy,art:G.week.art},y=G.you
 const score={delighted:5,pleased:4,neutral:3,hidden:3,cool:2,offended:1,furious:0}
 const talks=Object.entries(T.talks).map(([id,outs])=>{
  const avg=outs.reduce((s,x)=>s+score[x],0)/outs.length
  return {id,name:N.NPCS[id].name,count:outs.length,verdict:avg>=4.5?'went very well':avg>=3.5?'went well':avg>=2.5?'went all right':avg>=1.5?'went a little sour':'went badly',tone:avg>=3.5?'good':avg>=2.5?'ok':'bad'}
 })
 const notes=[]
 if(o.collapsed)notes.push('You fell asleep on the last train and woke at the end of the line.')
 else if(o.bed>1380)notes.push('You got in late. Mrs Greene\'s light was still on.')
 else if(o.homeAt<1110)notes.push('You were home before dark.')
 if(o.drank)notes.push('You\'ll feel those drinks in the morning.')
 if(G.weekday===4&&G.week.result)notes.push(`${cap(G.week.acct)}: ${G.week.result==='won'?'the client signed':'the client went elsewhere'}.`)
 if(G.flags.missedPitch===G.day)notes.push('You missed the presentation.')
 if(G.weekday===4)notes.push('Rent is due on Fridays.')
 const ledger=T.ledger.reduce((m,[k,v])=>{const e=m.find(x=>x[0]===k);if(e){e[1]+=v;e[2]++}else m.push([k,v,1]);return m},[])
 return {date:dateText(G),bedtime:clock(o.bed),ledger,start:T.money,end:y.money,talks,
  work:{acct:G.week.acct,copy:[T.copy,G.week.copy],art:[T.art,G.week.art]},
  you:{energy:[Math.round(T.energy),Math.round(y.energy)],stress:[Math.round(T.stress),Math.round(y.stress)],home:[Math.round(T.home),Math.round(y.home)]},
  notes,next:G.weekday===4?'The weekend':W.DAYS[(G.weekday+1)%7]}
}
function nextMorning(G){
 G.night=null;G.log=[]
 if(G.weekday===4){G.mode='weekend';G.talk=null;weekSummary(G);return}
 G.mode='play';G.day++
 startDay(G)
}
function weekSummary(G){
 const w=G.week
 narr(G,'Friday night. The week is over.')
 if(w.result)narr(G,cap(w.acct)+': '+(w.result==='won'?'the client signed.':'the client went elsewhere.'))
 for(const id of OFFICE)if(G.flags['leaving_'+id]===true)narr(G,N.NPCS[id].name+' handed in their notice this afternoon.')
 narr(G,'How will you spend the weekend?')
}
function weekend(G,choice){
 const y=G.you
 if(choice==='rest'){y.energy=95;y.home=clamp(y.home+20);y.stress=clamp(y.stress-25)}
 if(choice==='office'){y.energy=70;y.home=clamp(y.home-15);y.stress=clamp(y.stress+5);G.week.next=20;change(G.npcs.pruitt,{respect:3});change(G.npcs.hensley,{respect:3,liking:2})}
 if(choice==='neighbours'){y.energy=90;y.home=clamp(y.home+25);y.stress=clamp(y.stress-20);change(G.npcs.hattie,{liking:8,trust:4})}
 for(const id of OFFICE)if(G.flags['leaving_'+id]===true){G.flags['left_'+id]=true;G.flags['leaving_'+id]='done'
  for(const o in G.npcs)if(o!==id&&G.npcs[o].ties[id].liking>50)change(G.npcs[o],{val:-20})}
 const n=G.week.n+1
 G.history.push({...G.week})
 G.week={n,acct:W.ACCOUNTS[n%W.ACCOUNTS.length][0],client:W.ACCOUNTS[n%W.ACCOUNTS.length][1],copy:G.week.next||0,art:0,contrib:{},pitched:false,result:null}
 for(const p of G.plans)if(p.type==='steal_credit')p.done=true
 G.mode='play';G.day+=3
 startDay(G)
 for(const id of OFFICE)if(G.flags['left_'+id]&&G.flags['left_'+id+'_told']!==true){G.flags['left_'+id+'_told']=true;narr(G,N.NPCS[id].name+' has gone. Their desk was cleared over the weekend.')}
 narr(G,'This week: '+G.week.acct+'. The client presentation is Friday at three.')
}

// --- plans -----------------------------------------------------------------
function hintText(p,hub){
 const lines=N.HINTS[p.type],line=lines[hub]||lines.any
 return fmt(line,{owner:hub==='lou'?N.NPCS[p.owner].name:short(p.owner)})
}
function planDay(G){
 // A scheme already running, or one finished in the last week, isn't started again.
 const active=(o,t)=>G.plans.some(p=>p.owner===o&&p.type===t&&(!p.done||G.day-p.day<7))
 for(const p of G.plans){
  if(p.done)continue
  p.days++
  const o=G.npcs[p.owner]
  for(const [hub,ch] of [['lou',.5],['dee',.4],['margaret',.35]])if(hub!==p.owner&&!p.knownBy.includes(hub)&&rand(G)<ch)p.knownBy.push(hub)
  for(const id of OFFICE)if(id!==p.owner&&!p.knownBy.includes(id)&&rand(G)<N.NPCS[id].traits.gossip*.12)p.knownBy.push(id)
  if(p.type==='badmouth'){
   if(attitude(G,o)>-10||p.days>4){p.done=true;continue}
   change(G.npcs.pruitt,{respect:-4,trust:-2});change(G.npcs.hensley,{respect:-2})
  }
  if(p.type==='praise_up'){change(G.npcs.pruitt,{respect:3,trust:1});if(p.days>=3)p.done=true}
  if(p.type==='resign'){
   if(p.cancel||attitude(G,o)>35&&o.val>0){p.done=true;G.hidden.push(`${G.day}: ${short(p.owner)} decided to stay`);continue}
   if(p.days===2&&o.feel.trust>=40)G.approach.push({id:p.owner,kind:'resign_warn',plan:p.id,day:G.day})
   if(p.days>=4){G.flags['leaving_'+p.owner]=true;p.done=true}
  }
  if(p.type==='alliance'&&p.days>=2){G.approach.push({id:p.owner,kind:'alliance',day:G.day});p.done=true}
  if(p.type==='surprise'&&p.days>=2){G.flags.surprise=p.owner;p.done=true}
 }
 if(G.day<1)return // nobody schemes against a new face on day one
 for(const id in G.npcs){
  if(G.flags['left_'+id])continue
  const o=G.npcs[id],d=N.NPCS[id],a=attitude(G,o),dom=dominant(G,o)
  const start=(type,extra={})=>{G.plans.push({id:G.plans.length+1,type,owner:id,day:G.day,days:0,knownBy:[],seen:false,done:false,countered:false,...extra});G.hidden.push(`${G.day}: ${short(id)} began ${type}`)}
  if((id==='frank'||id==='hensley')&&G.weekday<=3&&!G.plans.some(p=>!p.done&&p.type==='steal_credit')&&!active(id,'steal_credit')&&(o.feel.resentment>35||a<-15)&&rand(G)<d.traits.ambition*.25)start('steal_credit')
  if(OFFICE.includes(id)&&id!=='pruitt'&&!active(id,'badmouth')&&(dom==='resentment'||dom==='disgust')&&a<-35&&rand(G)<.25+d.traits.gossip*.25)start('badmouth')
  if(OFFICE.includes(id)&&id!=='pruitt'&&!active(id,'praise_up')&&(dom==='gratitude'||a>55)&&rand(G)<.25)start('praise_up')
  if(['ruth','arthur','dee','teddy'].includes(id)&&!active(id,'resign')&&!G.flags['leaving_'+id]&&((o.gloom>=3&&a<25&&rand(G)<.4)||(id==='arthur'&&G.flags.arthur_go!=null&&!G.flags.arthur_go_started&&!G.flags.keep_arthur_ok)))
   {if(id==='arthur'&&G.flags.arthur_go!=null)G.flags.arthur_go_started=true;start('resign')}
  if((id==='hensley'||id==='frank')&&!G.flags['asked_'+id]&&a>35&&rand(G)<.3){G.flags['asked_'+id]=true;start('alliance')}
  if(['dee','hattie','teddy'].includes(id)&&!G.flags['surprised_'+id]&&a>60&&rand(G)<.2){G.flags['surprised_'+id]=true;start('surprise')}
 }
}
function seenPlan(G,type,owner){return G.plans.find(p=>!p.done&&p.seen&&p.type===type&&(!owner||p.owner===owner))}
function surpriseCheck(G){
 const who=G.flags.surprise;if(!who)return
 if(who==='hattie'&&G.place==='hall6'){G.flags.surprise=null;narr(G,'A covered dish sits outside your door, still warm, with a note in schoolteacher handwriting: For a boy who works too hard. H.G.');changeYou(G,{home:12,stress:-10})}
 if(who==='dee'&&G.place==='office'){G.flags.surprise=null;narr(G,'There is a cake on your desk. Iced in blue: TO THE BEST BOSS ON 21. -D. Someone has already had a slice.');changeYou(G,{stress:-15,energy:8})}
 if(who==='teddy'&&G.place==='recep22'){G.flags.surprise=null;narr(G,'Teddy presses two tickets into your hand. Giants, Sunday, the Stadium. "Don\'t argue, Nick. I owe you."');changeYou(G,{stress:-10,home:6})}
}

// --- talking ---------------------------------------------------------------
function judge(G,n,tone,base){
 const d=N.NPCS[n.id],m=mood(n)
 let s=base+(d.tones[tone]||0)+(W.MOODTONE[m][tone]||0)+attitude(G,n)/45
 if(n.conv>=2&&['tired','exhausted','irritable','angry','bored'].includes(m))s-=.6*(n.conv-1)
 if(n.conv>=4)s-=.4*(n.conv-3)
 if(G.you.energy<25)s-=.5
 s+=(rand(G)-.5)*(1+d.traits.fickle*2)
 return s
}
const outcomeOf=s=>s>=2.6?'delighted':s>=1.2?'pleased':s>=-.4?'neutral':s>=-1.6?'cool':s>=-3?'offended':'furious'
const rank=o=>OUTS.indexOf(o)
const REACT_CUE={delighted:'{n} lights up.',pleased:'{n} looks pleased.',neutral:'{n} doesn\'t react much either way.',cool:'{n} cools a little.',offended:'{n} stiffens.',furious:'{n} goes white.'}
const VERDICT={delighted:'Went down very well',pleased:'Went down well',neutral:'No harm done, no points either',cool:'Went down a little badly',offended:'Went down badly',furious:'Went down very badly',hidden:'You can\'t tell how that went'}
const OUT_FX={delighted:{liking:7,val:8,anger:-10},pleased:{liking:3,val:3,anger:-4},neutral:{},
 cool:{liking:-2,anger:6},offended:{liking:-5,resentment:5,anger:18,val:-5},furious:{liking:-8,resentment:10,disgust:4,anger:30,val:-10}}
function applyOutcome(G,n,out,tone){
 const d=N.NPCS[n.id]
 change(n,OUT_FX[out])
 const good=rank(out)>=4,bad=rank(out)<=1
 if(good){
  if(tone==='formal')change(n,{respect:3})
  if(tone==='blunt')change(n,{respect:4,trust:2})
  if(tone==='sympathy')change(n,{trust:4})
  if(tone==='warm')change(n,{liking:2})
  if(tone==='joke')change(n,{bore:-25})
  if(tone==='flatter'){change(n,{liking:2});if(d.traits.pride>.6)change(n,{respect:-2})}
 }
 if(bad){
  if(tone==='flatter')change(n,{disgust:4})
  if(tone==='joke')change(n,{resentment:2})
  if(tone==='blunt')change(n,{resentment:3})
  G.you.stress=clamp(G.you.stress+(out==='furious'?10:5))
 }
 if(out==='delighted'){G.you.stress=clamp(G.you.stress-4);record(G,'kind',n.id,1)}
 if(out==='offended'||out==='furious')record(G,'rude',n.id,out==='furious'?2:1)
 if(tone==='flatter'&&good)record(G,'flattered',n.id,1,true)
}
function startTalk(G,id,ap=null){
 const n=G.npcs[id],d=N.NPCS[id]
 n.conv=0;n.met=true
 G.talk={id,stage:'menu',ap,logStart:G.log.length,last:null}
 if(ap){
  const A=N.APPROACH[ap.kind]
  const line=ap.kind==='confront'?d.confront:ap.kind==='alliance'?A[id]:A.line
  narr(G,`${short(id)} comes over to you.`)
  say(G,fmt(line,{other:ap.other?short(ap.other):''}),id)
  G.talk.stage='opts';G.talk.kind='approach'
  G.talk.opts=A.options.map(o=>({...o,text:fmt(o.text,{other:ap.other?short(ap.other):''})}))
  return
 }
 const m=mood(n)
 say(G,fmt(pick(G,d.greet[m]),vars(G,id)),id)
 const a=attitude(G,n),b=bucket(a)
 if(b!=='neutral'&&rand(G)<.45)say(G,fmt(pick(G,d.att[b]),vars(G,id)),id)
 if((m==='angry'||m==='irritable')&&a<10)G.you.stress=clamp(G.you.stress+4)
 pass(G,2)
}
function topics(G){
 const id=G.talk.id,n=G.npcs[id],d=N.NPCS[id],L=[]
 L.push({k:'small',label:'Small talk'})
 if(d.team)L.push({k:'sports',label:d.team==='horses'?'Ask about the horses':'Talk about '+W.TEAMS[d.team].name})
 else if(d.sports.none)L.push({k:'sports',label:'Talk about sport'})
 L.push({k:'work',label:id==='hattie'||id==='lou'?'Ask about their day':'Talk about work'})
 L.push({k:'how',label:'Ask how they really are'})
 if(d.traits.gossip>=.2)L.push({k:'gossip',label:'Ask what they\'ve heard'})
 L.push({k:'praise',label:'Pay a compliment'})
 L.push({k:'vent',label:'Complain about someone'})
 if(d.favor&&n.favorDay!==G.day)L.push({k:'favor',label:'Ask a favour'})
 for(const p of d.personal){
  if(n.done[p.id])continue
  if(Object.entries(p.need).every(([k,v])=>n.feel[k]>=v))L.push({k:'personal',p,label:'Ask about '+p.label})
 }
 const steal=seenPlan(G,'steal_credit')
 if(id==='pruitt'&&steal&&!steal.countered)L.push({k:'warn',plan:steal,label:'Warn him about Friday'})
 if(id==='pruitt'&&G.flags.set_record)L.push({k:'record',label:'Set the record straight about the presentation'})
 const mine=G.plans.find(p=>!p.done&&p.seen&&p.owner===id&&['steal_credit','badmouth'].includes(p.type))
 if(mine)L.push({k:'confront',plan:mine,label:'Tell them you know what they\'re up to'})
 L.push({k:'bye',label:'Say goodbye'})
 return L
}
function sportsOpts(G,id){
 const d=N.NPCS[id]
 if(!d.team)return [{tone:'warm',text:'Follow any sport?',base:0}]
 const r=G.results[d.team],T=W.TEAMS[d.team].name
 if(d.team==='horses'){
  if(!r)return [{tone:'joke',text:'Any tips for tomorrow?',base:.5}]
  return r.res==='win'?[{tone:'warm',text:'I hear your horse came in.',base:1.2},{tone:'joke',text:'Even a blind man finds a winner sometimes.',base:-.4}]
   :[{tone:'sympathy',text:'Bad day at Aqueduct?',base:.8},{tone:'joke',text:'Maybe bet on the jockey next time.',base:-.6},{tone:'blunt',text:'You should stop betting, Frank.',base:-1.4}]
 }
 if(!r)return [{tone:'warm',text:`How are ${T} looking this season?`,base:.5},{tone:'joke',text:`Still following ${T}? Brave.`,base:-.2}]
 return r.res==='win'?[{tone:'warm',text:`Great result for ${T}!`,base:1.2},{tone:'joke',text:`Even ${T} get lucky sometimes.`,base:-.8},{tone:'formal',text:`Congratulations on ${T}.`,base:.6}]
  :[{tone:'sympathy',text:`Tough break for ${T}.`,base:1},{tone:'joke',text:`${T}? I hear they're taking up knitting.`,base:-1.6},{tone:'blunt',text:'They had it coming, frankly.',base:-1.2}]
}
function openTopic(G,tp){
 const T=G.talk,id=T.id,d=N.NPCS[id],n=G.npcs[id]
 T.topic=tp
 const v=vars(G,id)
 if(tp.k==='bye'){narr(G,'You say goodbye.');G.talk=null;return}
 let opts
 if(tp.k==='small')opts=[{tone:'warm',text:'How are you keeping?',base:.3},{tone:'joke',text:'Another day, another dollar. Less taxes.',base:.2},{tone:'formal',text:'Good day. I trust all is well.',base:.2}]
 if(tp.k==='sports')opts=sportsOpts(G,id)
 if(tp.k==='work')opts=[{tone:'warm',text:'How\'s the work going?',base:.3},{tone:'blunt',text:fmt('Where are we on {acct}?',v),base:0},{tone:'flatter',text:'Best work on the floor, I hear.',base:0}]
 if(tp.k==='how')opts=[{tone:'sympathy',text:'How are you, really?',base:.5},{tone:'joke',text:'You look like you\'ve been through the wringer.',base:-.4},{tone:'formal',text:'Is everything all right?',base:0}]
 if(tp.k==='gossip')opts=[{tone:'warm',text:'Heard anything interesting?',base:0},{tone:'joke',text:'What\'s the word from the rumour mill?',base:.2},{tone:'blunt',text:'Who\'s been talking about me?',base:-.4}]
 if(tp.k==='praise')opts=[{tone:'warm',text:'That was fine work. I mean it.',base:.6},{tone:'flatter',text:'You\'re the best in the building.',base:.2}]
 if(tp.k==='favor')opts=[{tone:'warm',text:fmt(d.favor.ask,v),base:.4},{tone:'blunt',text:'I need something from you. '+fmt(d.favor.ask,v),base:-.2}]
 if(tp.k==='personal'){say(G,fmt(tp.p.prompt,v),id);opts=tp.p.options}
 if(tp.k==='warn')opts=[{tone:'formal',text:'Sir, about Friday. The design is mine, and the details are Ruth\'s where they\'re hers.',base:.6},{tone:'blunt',text:'Someone means to take credit for my work on Friday.',base:.2}]
 if(tp.k==='record')opts=[{tone:'formal',text:'Sir, about the presentation. That design was mine.',base:.4},{tone:'blunt',text:'You were told a story on Friday. It wasn\'t true.',base:0}]
 if(tp.k==='confront')opts=[{tone:'blunt',text:'I know what you\'re planning. Drop it.',base:0},{tone:'warm',text:'Whatever\'s going on, let\'s settle it between us.',base:.4}]
 if(tp.k==='vent'){
  T.stage='vent'
  T.targets=Object.keys(G.npcs).filter(o=>o!==id&&!G.flags['left_'+o]&&G.npcs[o].met)
  if(!T.targets.length){narr(G,'You can\'t think of anyone you know well enough to complain about.');T.stage='menu';return}
  T.opts=T.targets.map(o=>({label:N.NPCS[o].name}))
  return
 }
 T.stage='opts';T.opts=opts
}
function choose(G,i){
 if(G.mode==='weekend'){weekend(G,['rest','office','neighbours'][i]);return}
 const T=G.talk;if(!T)return
 if(T.stage==='menu'){const tp=topics(G)[i];if(tp)openTopic(G,tp);return}
 if(T.stage==='vent'){
  const X=T.targets[i];if(!X)return
  T.ventTarget=X;T.stage='opts'
  T.opts=[{tone:'blunt',text:`Between us, ${short(X)} is getting on my nerves.`,base:0},{tone:'joke',text:`Has ${short(X)} always been like this, or is it me?`,base:.2}]
  return
 }
 if(T.stage==='opts'){const o=T.opts[i];if(o)resolve(G,o);return}
 if(T.stage==='pitch'){const o=T.opts[i];if(o)pitchChoice(G,o);return}
}
function resolve(G,o){
 const T=G.talk,id=T.id,n=G.npcs[id],d=N.NPCS[id],v=vars(G,id),tp=T.topic||{}
 let tone=o.tone
 if(G.you.stress>70&&tone!=='blunt'&&rand(G)<(G.you.stress-60)/90){tone='blunt';narr(G,'It comes out sharper than you meant.')}
 say(G,o.text,'you')
 let base=o.base||0
 if(T.ventTarget){const tie=attitude(G,n,T.ventTarget);base+=clamp(-tie/30,-2,2)}
 const out=outcomeOf(judge(G,n,tone,base)),good=rank(out)>=3
 applyOutcome(G,n,out,tone)
 // What you can read in their face. Guarded people give little away.
 const guarded=d.traits.mask>.55&&n.feel.trust<50&&out!=='delighted'&&out!=='furious'
 T.last={out:guarded?'hidden':out,tone,verdict:VERDICT[guarded?'hidden':out],cue:guarded?`${short(id)}'s face gives nothing away.`:fmt(REACT_CUE[out],{n:short(id)})}
 if(G.today)(G.today.talks[id]=G.today.talks[id]||[]).push(T.last.out)
 const react=()=>say(G,fmt(pick(G,d.react[out]),v),id)
 const scripted=T.kind==='approach'||tp.k==='personal'
 if(scripted){
  say(G,fmt(good?o.good:o.bad,v),id)
  if(good&&o.fx)change(n,o.fx)
  if(!good)change(n,{liking:-2})
  if(o.state)change(n,o.state)
  if(o.you)changeYou(G,o.you)
  if(o.time)pass(G,o.time)
  if(good&&o.other)for(const k in o.other)change(G.npcs[k],o.other[k])
  if(o.flag&&(good||o.flag==='arthur_go'))G.flags[fmt(o.flag,{owner:id})]=G.day
  if(o.mem)record(G,o.mem.kind,o.mem.target,o.mem.w)
  if(o.reveal&&good)revealPlan(G,id,true)
  if(tp.k==='personal')n.done[tp.p.id]=true
  if(T.kind==='approach'){
   const ap=T.ap
   if(o.stay&&good){const p=G.plans.find(p=>p.id===ap.plan);if(p)p.cancel=true}
   if(o.lie&&!good)record(G,'lied',id,2)
   if(o.side==='with'&&ap.other)record(G,'sided',ap.other,1)
   if(o.side==='against'&&ap.other){record(G,'sided',id,1);change(G.npcs[ap.other],{liking:4})}
   if(ap.kind==='alliance'&&good&&o.flag&&id==='hensley')record(G,'sided','pruitt',2)
   if(ap.kind==='confront'&&good)n.mem=n.mem.filter(m=>m.kind!=='badmouthed'||m.target!==id)
  }
 }else{
  // A question gets an answer. The stock reactions are for compliments and
  // for strong feelings; offended or furious people don't answer at all.
  const strong=out==='delighted'||out==='offended'||out==='furious',sulk=rank(out)<=1
  if(strong||tp.k==='praise')react()
  if(!sulk){
   const m=mood(n),feel=['elated','happy'].includes(m)?'good':['content','bored'].includes(m)?'ok':'bad'
   if(tp.k==='small')say(G,fmt(d.small[feel],v),id)
   if(tp.k==='sports'&&d.team&&G.results[d.team])say(G,fmt(d.sports[G.results[d.team].res],v),id)
   else if(tp.k==='sports'&&d.team)say(G,fmt(d.small[feel],v),id)
   else if(tp.k==='sports')say(G,d.sports.none,id)
   if(tp.k==='work')say(G,fmt(n.val>=0?d.work.good:d.work.bad,v),id)
   if(tp.k==='vent')narr(G,good?(attitude(G,n,T.ventTarget)<0?`${short(id)} nods. No fan of ${short(T.ventTarget)} either.`:`${short(id)} listens, and doesn't take the bait.`):`${short(id)} looks uncomfortable.`)
  }
  if(tp.k==='how'&&good){
   if(n.feel.trust>=35||rank(out)>=4){
    const m=mood(n);narr(G,`You gather ${short(id)} is ${m==='content'?'all right, really':m}.`+(n.why?` ${short(id)} ${n.why}.`:''))
    change(n,{trust:3})
   }else narr(G,`${short(id)} isn't going to tell you.`)
  }
  if(tp.k==='gossip')gossipTo(G,id,out,tone)
  if(tp.k==='praise')record(G,'praised',id,1)
  if(tp.k==='vent'){
   const X=T.ventTarget
   record(G,'badmouthed',X,2,true);n.mem.push({id:++G.memId,kind:'badmouthed',target:X,w:2,day:G.day,hops:0});trim(n)
   if(good&&attitude(G,n,X)<0)change(n,{trust:4})
   T.ventTarget=null
  }
  if(tp.k==='favor')favor(G,id,out)
  if(tp.k==='warn'){
   if(good){tp.plan.countered=true;say(G,'Noted, Hale. I\'ll be watching the room.','pruitt');record(G,'sided',tp.plan.owner,1,true)}
  }
  if(tp.k==='record'){
   G.flags.set_record=false
   if(good){change(n,{respect:4});changeTie(n,G.flags.thief,{respect:-6,trust:-6});say(G,'I see. Thank you for telling me.','pruitt')}
  }
  if(tp.k==='confront'){
   const p=tp.plan
   if(good&&(n.feel.fear+n.feel.respect>60||rank(out)>=4)){p.done=true;say(G,'...Fine. Fine. Forget it.',id);change(n,{fear:6})}
   else{change(n,{resentment:8});say(G,'I don\'t know what you\'re talking about.',id)}
  }
 }
 n.conv++
 pass(G,4)
 if(out==='furious'||T.kind==='approach'){
  if(out==='furious')narr(G,`${short(id)} has nothing more to say to you.`)
  G.talk=null;return
 }
 T.stage='menu';T.topic=null
}
function gossipTo(G,id,out,tone){
 const n=G.npcs[id],d=N.NPCS[id]
 if(rank(out)<3||n.feel.trust<22){say(G,'I don\'t know anything.',id);return}
 say(G,d.gossipOpen,id)
 if(revealPlan(G,id))return
 const about=n.mem.filter(m=>m.via&&G.day-m.day<4).sort((a,b)=>Math.abs(b.w)-Math.abs(a.w))[0]
 if(about&&(tone==='blunt'||rand(G)<.6)){
  const what={kind:'how nice you were to',rude:'how you spoke to',praised:'what you said about',badmouthed:'what you said about',credit_taken:'the credit you took from',credit_given:'how you credited',sided:'whose side you took against',late:'what time you got in',drunk:'how much you drank at Kerrigan\'s',lied:'what you told',betrayed:'what you did to',flattered:'how you buttered up',helped:'how you helped',blamed:'the presentation'}[about.kind]||'you'
  say(G,`${short(about.via)} was telling me about ${what}${about.target?' '+short(about.target):''}.`,id)
  return
 }
 // Otherwise, news about other people.
 const ids=Object.keys(n.ties).filter(o=>!G.flags['left_'+o])
 const sour=ids.map(a=>ids.map(b=>[a,b])).flat().filter(([a,b])=>a!==b&&G.npcs[a].ties[b].resentment>=40)
 if(sour.length){const [a,b]=pick(G,sour);say(G,`${short(a)} can't stand ${short(b)} at the moment. You didn't hear it from me.`,id);return}
 const sad=Object.values(G.npcs).find(o=>o.id!==id&&o.why&&o.loc!=='gone')
 if(sad){say(G,`${short(sad.id)} ${sad.why}. Go easy.`,id);return}
 say(G,'Quiet week. Too quiet.',id)
}
function revealPlan(G,id,force=false){
 const p=G.plans.find(p=>!p.done&&!p.seen&&p.owner!==id&&(p.knownBy.includes(id)||force))
 if(!p)return false
 p.seen=true
 say(G,hintText(p,['lou','dee','margaret'].includes(id)?id:'any'),id)
 return true
}
function favor(G,id,out){
 const n=G.npcs[id],d=N.NPCS[id],f=d.favor,w=G.week,v=vars(G,id)
 n.favorDay=G.day
 const yes=rank(out)>=4||(rank(out)===3&&(n.feel.gratitude>15||n.feel.liking>55))
 say(G,fmt(yes?f.yes:f.no,v),id)
 if(!yes)return
 if(n.feel.gratitude>0)change(n,{gratitude:-10});else change(n,{liking:-3})
 if(f.kind==='copy'){w.copy=clamp(w.copy+(id==='ruth'?15:12));w.contrib[id]=1}
 if(f.kind==='art'){w.art=clamp(w.art+30);w.contrib[id]=1}
 if(f.kind==='typing')w.copy=clamp(w.copy+6)
 if(f.kind==='cover')G.flags.cover=G.day
 if(f.kind==='intel'){if(id==='lou'){if(!revealPlan(G,id,true))say(G,'Nothing worth telling yet. When there is, you\'ll hear.','lou')}else{w.copy=clamp(w.copy+7);w.art=clamp(w.art+4)}}
 if(f.kind==='home')changeYou(G,{home:8})
}

// --- the pitch -------------------------------------------------------------
function pitchStart(G){
 const w=G.week
 w.pitched=true
 const pr=G.npcs.pruitt,s=w.copy*.55+w.art*.45+rand(G)*25+attitude(G,pr)/8-(w.art<10?10:0)
 w.result=s>=60?'won':'lost'
 narr(G,`Three o'clock. The ${w.client} people sit along one side of the walnut table. Pruitt at the head, Hensley pacing, Teddy holding the easel steady.`)
 narr(G,w.art<10?'There is no model, only a sketch on tracing paper. You see the client notice.':w.art<40?'The model is decent, if hurried.':'Arthur\'s model sits under the lamp like a jewel. The client leans in.')
 narr(G,w.copy<30?'The drawings are thin, and you know it.':w.copy<70?'The drawings hold up.':'The drawings sing. The client\'s engineer nods at the sections.')
 narr(G,w.result==='won'?'The client\'s man puts his pen down. "Gentlemen, I think we have an architect."':'The client\'s man thanks everyone very much for their time. Everyone knows what that means.')
 const mood=w.result==='won'?{val:18}:{val:-15}
 for(const id of OFFICE)change(G.npcs[id],mood)
 if(w.result==='won'){G.you.wins++;changeYou(G,{money:25,stress:-10},'Bonus: the client signed');change(G.npcs.hensley,{val:15});change(G.npcs.pruitt,{respect:4})}
 else{G.you.losses++;changeYou(G,{stress:12});change(G.npcs.pruitt,{anger:20});if(attitude(G,G.npcs.hensley)<0)record(G,'blamed',null,1,true)}
 const steal=G.plans.find(p=>!p.done&&p.type==='steal_credit')
 G.talk={id:'pruitt',stage:'pitch',kind:'pitch'}
 if(steal&&!steal.countered&&G.npcs[steal.owner].loc==='conf'){
  G.talk.steal=steal
  say(G,steal.owner==='frank'?'Glad the elevations landed. Took me all week, those.':'My boys worked day and night on those drawings. Didn\'t you, Teddy?',steal.owner)
  narr(G,'Every head turns to '+short(steal.owner)+'. It was your work.')
  G.talk.opts=[{k:'letgo',text:'(Say nothing.)'},{k:'correct',text:'"Actually, that\'s my design. Some of the details are Ruth\'s."'},{k:'later',text:'(Smile. Deal with it afterwards.)'}]
  return
 }
 if(steal&&steal.countered)narr(G,`${short(steal.owner)} opens his mouth, catches Pruitt's eye, and closes it again.`)
 creditOpts(G)
}
function creditOpts(G){
 const c=G.week.contrib,T=G.talk
 narr(G,'Pruitt turns to you. "Hale. Your job. Who do we thank?"')
 T.opts=[]
 if(c.ruth)T.opts.push({k:'ruth',text:'"The details are Ruth Feldman\'s. She should take a bow."'})
 if(c.arthur)T.opts.push({k:'arthur',text:'"Arthur\'s model carried it."'})
 if(c.frank)T.opts.push({k:'frank',text:'"Frank drew the elevations."'})
 T.opts.push({k:'team',text:'"It was the whole team."'},{k:'self',text:'"Thank you. I\'m proud of this one."'})
}
function pitchChoice(G,o){
 const T=G.talk,c=G.week.contrib,pr=G.npcs.pruitt
 say(G,o.text,'you')
 if(T.steal){
  const p=T.steal,owner=p.owner
  p.done=true;T.steal=null
  if(o.k==='letgo'){changeTie(pr,owner,{respect:8});change(pr,{respect:-3});changeYou(G,{stress:12});narr(G,`Pruitt nods at ${short(owner)}. "Good work." Nobody looks at you.`);G.flags.thief=owner}
  if(o.k==='correct'){
   if(pr.feel.respect>=pr.ties[owner].respect){changeTie(pr,owner,{respect:-10,trust:-8});change(G.npcs[owner],{resentment:20,fear:10});change(pr,{respect:4});narr(G,`Pruitt looks from you to ${short(owner)} and back. "I see." ${short(owner)} studies the table.`)}
   else{change(pr,{respect:-5});change(G.npcs[owner],{resentment:10});narr(G,'Pruitt winces. "Not in front of the client, Hale."')}
  }
  if(o.k==='later'){G.flags.set_record=true;G.flags.thief=owner;narr(G,'You smile. You can count to ten. You will see Pruitt afterwards.')}
  creditOpts(G);return
 }
 const helpers=Object.keys(c)
 if(o.k==='ruth'||o.k==='arthur'||o.k==='frank'){
  record(G,'credit_given',o.k,3);change(G.npcs[o.k],{gratitude:15,liking:8});change(pr,{respect:2})
  changeTie(pr,o.k,{respect:6})
 }
 if(o.k==='team'){for(const id of PITCHERS)change(G.npcs[id],{liking:2});for(const h of helpers)change(G.npcs[h],{gratitude:4});if(G.flags.promise_ruth!=null&&c.ruth)change(G.npcs.ruth,{resentment:6})}
 if(o.k==='self'){
  change(pr,{respect:6});change(G.npcs.hensley,{respect:3})
  for(const h of helpers){
   const promised=(h==='ruth'&&G.flags.promise_ruth!=null)||(h==='frank'&&G.flags.pact_frank!=null)
   record(G,promised?'betrayed':'credit_taken',h,3)
   change(G.npcs[h],promised?{resentment:20,disgust:10,trust:-20}:{resentment:12,disgust:5})
  }
 }
 // Leaving someone out who helped stings.
 for(const h of helpers)if(o.k!==h&&o.k!=='team'&&o.k!=='self')change(G.npcs[h],{resentment:4})
 narr(G,'The meeting breaks up. Somebody opens a window.')
 G.talk=null
}
function pitchAbsent(G){
 const w=G.week;if(w.pitched)return
 w.pitched=true
 const s=w.copy*.55+w.art*.45+rand(G)*25-15
 w.result=s>=60?'won':'lost'
 change(G.npcs.pruitt,{respect:-8,anger:15});record(G,'late',null,2,true)
 const steal=G.plans.find(p=>!p.done&&p.type==='steal_credit')
 if(steal){steal.done=true;changeTie(G.npcs.pruitt,steal.owner,{respect:6})}
 if(w.result==='won')G.you.wins++;else G.you.losses++
 for(const id of OFFICE)change(G.npcs[id],w.result==='won'?{val:12}:{val:-15})
 G.flags.missedPitch=G.day
 narr(G,'Somewhere above you, the presentation went ahead without you.')
}

// --- doing things ----------------------------------------------------------
function actions(G){
 if(G.mode==='night')return [{k:'morning',label:G.weekday===4?'On to the weekend':'Go to sleep. Next: '+W.DAYS[(G.weekday+1)%7]+' morning'}]
 if(G.mode==='weekend')return [{k:'wk',label:'Rest at home'},{k:'wk',label:'Go into the office on Saturday'},{k:'wk',label:'Spend Saturday with Mrs Greene and the neighbours'}]
 if(G.talk){
  const T=G.talk
  if(T.stage==='menu')return topics(G).map(t=>({k:'say',label:t.label,topic:t.k}))
  const back=T.kind==='approach'||T.stage==='pitch'||(T.topic&&T.topic.k==='personal')?[]:[{k:'back',label:'Back'}]
  if(T.stage==='vent')return T.opts.map(o=>({k:'say',label:o.label})).concat(back)
  return T.opts.map(o=>({k:'say',label:o.text,tone:o.tone})).concat(back)
 }
 const P=W.PLACES[G.place],A=[],ppl=[],go=[],doo=[]
 const lc=s=>s.replace(/^(The|Your) /,m=>m.toLowerCase())
 for(const id in G.npcs)if(G.npcs[id].loc===G.place)ppl.push({k:'talk',id,label:'Talk to '+short(id),g:'people'})
 if(P.lift){
  // Inside Car 3: stepping out is always the first choice.
  const at=G.liftAt[G.place]
  go.push({k:'go',to:P.lift.floors[at],label:'Step out at '+floorName(at),g:'go'})
  for(const f in P.lift.floors)if(f!==at)go.push({k:'lift',L:G.place,f,label:(f==='G'||Number(f)<Number(at)?'Ride down to ':'Ride up to ')+floorName(f),g:'go'})
 }else for(const e of P.exits){
  const Q=W.PLACES[e]
  if(!Q.lift){go.push({k:'go',to:e,label:'Go to '+lc(Q.name),g:'go'});continue}
  const here=Object.keys(Q.lift.floors).find(f=>Q.lift.floors[f]===G.place)
  for(const f in Q.lift.floors)if(f!==here){
   const down=f==='G'||f==='1'||Number(f)<Number(here)
   go.push({k:'lift',L:e,f,label:`Take ${e==='lift_las'?'Car 3':'the lift'} ${down?'down':'up'} to ${floorName(f)}`,g:'go'})
  }
 }
 if(P.travel){go.push({k:'subway',to:P.travel,label:'Take the IRT '+(P.travel==='mad49'?'and the shuttle to Grand Central':'uptown to West 86th Street')+' (30 min, 15¢)',g:'go'});go.push({k:'taxi',to:P.travel,label:'Take a taxi (20 min, $1.40)',g:'go'})}
 if(G.place==='mad49'&&G.weekday===3&&G.t>=1170&&G.flags.five_spot!=null&&!G.flags.five_spot_went)go.push({k:'fivespot',label:'Take a cab down to the Five Spot to meet Arthur ($1.40)',g:'go'})
 if(P.stand&&G.you.paper!==G.day)doo.push({k:'paper',label:'Buy the Times (5¢)'})
 if(G.you.paper===G.day)doo.push({k:'read',label:'Read the paper'})
 if(P.desk&&G.weekday<5){doo.push({k:'work',label:`Work on the drawings for ${G.week.acct} (1 hour)`});doo.push({k:'layout',label:'Knock up a rough model yourself (1 hour)'})}
 if(P.coffee)doo.push({k:'coffee',label:'Get a coffee'})
 if(P.machine&&G.weekday<5){if(!G.week.calc)doo.push({k:'calc',label:`Hand in the structural calculations for ${G.week.acct} (printout tomorrow)`});doo.push({k:'watch',label:'Watch the tape units for a while'})}
 if(G.place==='kerrigans'){doo.push({k:'drink',label:'Have a drink (60¢)'});doo.push({k:'eat',label:'Have the chop and a beer (95¢)'})}
 if(G.place==='apt'){
  if(G.t<660&&!G.flags['ate'+G.day])doo.push({k:'breakfast',label:'Make breakfast'})
  if(G.t>=1020)doo.push({k:'dinner',label:'Cook something'})
  doo.push({k:'radio',label:'Listen to the radio'})
  if(G.t>=1140||G.t<300)doo.push({k:'sleep',label:G.t<1260?'Turn in early':'Go to bed'})
 }
 for(const d of doo)d.g='do'
 // The way back to where you came from goes last, so the first choice moves you on.
 const back=x=>x.to===G.came||(x.k==='lift'&&W.PLACES[x.L].lift.floors[x.f]===G.came)?1:0
 if(!P.lift)go.sort((a,b)=>back(a)-back(b))
 if(P.lift)A.push(...go,...ppl,...doo);else A.push(...ppl,...go,...doo)
 A.push({k:'wait',label:'Wait a quarter of an hour',g:'do'})
 return A
}
function act(G,i){
 const a=actions(G)[i];if(!a)return
 if(a.k==='morning'){nextMorning(G);return}
 if(a.k==='wk'){weekend(G,['rest','office','neighbours'][i]);return}
 if(a.k==='back'){G.talk.stage='menu';G.talk.topic=null;G.talk.ventTarget=null;return}
 if(a.k==='say'){choose(G,i);return}
 const y=G.you
 if(a.k==='talk'){startTalk(G,a.id);return}
 if(a.k==='go'||a.k==='lift'||a.k==='subway'||a.k==='taxi')G.came=W.PLACES[G.place].lift?G.came:G.place
 if(a.k==='go'){
  const Q=W.PLACES[a.to]
  if(Q.lift){G.liftAt[a.to]=Object.keys(Q.lift.floors).find(f=>Q.lift.floors[f]===G.place);pass(G,1);G.place=a.to;narr(G,Q.name+'.')}
  else{pass(G,W.PLACES[G.place].lift?1:2);G.place=a.to}
  placeAll(G);arriveCheck(G);surpriseCheck(G);return
 }
 if(a.k==='lift'){
  const Q=W.PLACES[a.L],lou=a.L==='lift_las'&&G.npcs.lou.loc==='lift_las'
  pass(G,2)
  if(a.L==='lift_ard'){narr(G,'The Ardmore lift thinks about it, then creaks '+(a.f==='1'?'down to the lobby.':'up to the sixth floor.'));G.place=Q.lift.floors[a.f]}
  else if(lou){
   const was=G.place;G.liftAt.lift_las=a.f;G.place='lift_las'
   narr(G,(W.PLACES[was].lift?'':'You step into Car 3. ')+'Lou swings the lever. The needle sweeps round to '+floorName(a.f)+'.')
  }else{narr(G,'The night car whines along the shaft on its own.');G.place=Q.lift.floors[a.f]}
  placeAll(G);arriveCheck(G);surpriseCheck(G);return
 }
 if(a.k==='subway'||a.k==='taxi'){
  if(a.k==='taxi'&&y.money<1.4){narr(G,'You haven\'t the fare.');return}
  const rush=(G.t>=480&&G.t<570)||(G.t>=1020&&G.t<1110)
  if(G.place==='mad49'&&G.weekday<5&&G.t<1005&&G.t>600)for(const id of ['margaret','dee']){const n=G.npcs[id];if(n.loc!=='gone'){const m={id:++G.memId,kind:'late',target:null,w:1,day:G.day};n.mem.push(m);applyMem(G,n,m,.6)}}
  if(a.k==='subway'){changeYou(G,{money:-.15,stress:rush?5:1},'IRT fare');pass(G,30);narr(G,rush?'The IRT is packed. Someone\'s umbrella spends the journey in your ribs.':'The IRT rattles under Broadway. You read other people\'s newspapers.')}
  else{changeYou(G,{money:-1.4},'Taxi');pass(G,20);narr(G,'The cabbie has opinions about Eisenhower. You let him have them.')}
  G.place=a.to;placeAll(G);arriveCheck(G);return
 }
 if(a.k==='paper'){changeYou(G,{money:-.05},'The Times');y.paper=G.day;narr(G,'You fold the Times under your arm.');pass(G,1);return}
 if(a.k==='read'){
  narr(G,'You read the paper.')
  for(const k in G.results){const r=G.results[k],T=W.TEAMS[k];narr(G,k==='horses'?`Aqueduct, fourth race: ${r.opp} ${r.res==='win'?'wins at 8 to 1':'finishes out of the money'}.`:`${T.name[0].toUpperCase()+T.name.slice(1)} ${r.res==='win'?'beat':'lost to'} ${r.opp}.`)}
  for(const e of G.events)if(e.public===true)narr(G,e.text)
  pass(G,15);return
 }
 if(a.k==='work'){
  const gain=Math.round(8+y.energy/12-y.stress/25)
  G.week.copy=clamp(G.week.copy+gain);changeYou(G,{energy:-10,stress:5});pass(G,60)
  narr(G,G.week.copy<30?'You draw a line, then erase most of it.':G.week.copy<70?'The drawings are taking shape.':'It\'s good. You step back from the table to make sure.')
  return
 }
 if(a.k==='layout'){G.week.art=clamp(G.week.art+6);changeYou(G,{energy:-8,stress:3});pass(G,60);narr(G,'Your model looks like an engineer built it. Arthur would wince.');return}
 if(a.k==='coffee'){
  if(G.flags.no_coffee){narr(G,'The Silex is cold and has a note taped to it.');return}
  y.coffee++;changeYou(G,{energy:Math.max(2,14-y.coffee*4)});pass(G,10);narr(G,'Coffee, the colour of a filing cabinet.');return
 }
 if(a.k==='drink'){
  y.drinks++;changeYou(G,{money:-.6,stress:-10,energy:-3,home:-3},'Rye at Kerrigan\'s')
  for(const id in G.npcs){const n=G.npcs[id];if(n.loc==='kerrigans'&&N.NPCS[id].traits.drinker>.5)change(n,{liking:3})}
  if(y.drinks===3)record(G,'drunk',null,1,true)
  pass(G,30);narr(G,y.drinks>=3?'The mirror behind the bar has started to sway.':'Rye, with a splash.');return
 }
 if(a.k==='eat'){changeYou(G,{money:-.95,energy:12,stress:-4},'Chop and a beer');pass(G,40);narr(G,'The chop is better than it has any right to be.');return}
 if(a.k==='breakfast'){G.flags['ate'+G.day]=true;changeYou(G,{energy:8,stress:-2});pass(G,20);narr(G,'Toast, coffee, and the radio news from Washington.');return}
 if(a.k==='dinner'){changeYou(G,{energy:10,home:6,stress:-4});pass(G,45);narr(G,'Eggs, toast, a tin of soup. A feast for one.');return}
 if(a.k==='radio'){changeYou(G,{stress:-8,home:3});pass(G,30);narr(G,'WQXR plays something by Brahms. Then a man tells you about cigarettes.');return}
 if(a.k==='sleep'){goToBed(G);return}
 if(a.k==='calc'){G.week.calc=G.day;changeYou(G,{energy:-4});pass(G,20);narr(G,'The keypunch operators turn your figures into a tray of cards. The operator slots them into tonight\'s run, between a bridge for the Port Authority and somebody\'s payroll.');return}
 if(a.k==='watch'){changeYou(G,{stress:-5});pass(G,15);narr(G,'The reels twitch, pause, spin, pause. The console lights flicker in patterns only the operator pretends to understand. It is oddly calming.');return}
 if(a.k==='fivespot'){
  G.flags.five_spot_went=true;changeYou(G,{money:-1.4,stress:-12,energy:-15,home:-6},'Cab to the Five Spot')
  change(G.npcs.arthur,{liking:12,trust:10,val:20})
  narr(G,'Cooper Square. Smoke, a low ceiling, and a man at the piano who seems to be arguing with it and winning. Arthur doesn\'t say a word for an hour, then says, "You see?" You do.')
  pass(G,150);G.place='w86';narr(G,'A cab home. Your ears ring all the way up Broadway.');placeAll(G);arriveCheck(G);return
 }
 if(a.k==='wait'){pass(G,15);arriveCheck(G);return}
}

// --- what the player sees ----------------------------------------------
function view(G){
 const P=W.PLACES[G.place]
 const desc=P.desc[phase(G.t)]||P.desc.any||P.desc.day
 const people=[]
 for(const id in G.npcs){
  const n=G.npcs[id];if(n.loc!==G.place)continue
  const d=N.NPCS[id],sm=surface(G,n),act=d.doing[G.place]
  people.push(sm==='content'&&act?`${d.short} is ${act}.`:fmt(N.CUES[sm],{n:d.short})+(act?` ${d.short} is ${act}.`:''))
 }
 const y=G.you
 const T=G.talk,who=T&&short(T.id)
 const prompt=G.mode==='night'?'The day is done.':G.mode==='weekend'?'How will you spend the weekend?':!T?'What do you do?':
  T.stage==='menu'?`Talking to ${who}. Step 1 of 2: what do you want to talk about?`:
  T.stage==='vent'?'Who do you want to complain about?':
  T.stage==='pitch'?'What do you say?':
  T.kind==='approach'?`${who} is waiting for an answer. How do you respond?`:
  `Step 2 of 2: how do you say it? The tone matters as much as the words.`
 const conv=T?{id:T.id,name:N.NPCS[T.id].name,role:N.NPCS[T.id].role,mood:surface(G,G.npcs[T.id]),cue:fmt(N.CUES[surface(G,G.npcs[T.id])],{n:short(T.id)}),lines:G.log.slice(T.logStart||0),last:T.last}:null
 return {night:G.mode==='night'?G.night:null,conv,prompt,where:whereText(G.place),stage:T?T.stage:null,date:dateText(G),time:clock(G.t),place:P.name,desc,people,log:G.log,actions:actions(G),
  talking:G.talk?N.NPCS[G.talk.id].name:null,mode:G.mode,
  you:{energy:Math.round(y.energy),stress:Math.round(y.stress),home:Math.round(y.home),money:y.money.toFixed(2)},
  week:{acct:G.week.acct,copy:G.week.copy,art:G.week.art}}
}
function whereText(pl){
 const P=W.PLACES[pl]
 if(P.area==='ardmore')return pl==='lobby_ard'?'The Ardmore, West 86th Street · ground floor':'The Ardmore, West 86th Street · sixth floor'
 if(P.area==='agency')return 'Pruitt, Hensley & Dane, Architects · the Lassiter Building, floor '+P.floor
 if(pl==='lobby_las')return 'The Lassiter Building, 112 East 46th Street · ground floor'
 if(pl==='lift_las')return 'The Lassiter Building · in the lift'
 if(pl==='w86')return 'Upper West Side, outside your building'
 return 'Midtown, by Grand Central'
}
// Your notebook: impressions, not numbers. The less someone trusts you, the
// less you can read them.
function notebook(G){
 const lines=[]
 for(const id in G.npcs){
  const n=G.npcs[id],d=N.NPCS[id];if(!n.met)continue
  const noise=((hash(G.day*31+id.length*7+id.charCodeAt(0))%100)/100-.5)*(70-n.feel.trust*.5)
  const a=attitude(G,n)+noise
  const word=G.flags['left_'+id]?'has left the firm':a>55?'thinks highly of you':a>20?'seems to like you':a>-20?'is hard to read':a>-50?'is cool towards you':'has something against you'
  lines.push(`${d.name}, ${d.role.toLowerCase()}: ${word}.`)
 }
 const notes=[]
 if(G.flags.promise_ruth!=null)notes.push('You promised Ruth her initials on her drawings.')
 if(G.flags.pact_frank!=null)notes.push('You shook hands with Frank on keeping it clean.')
 if(G.flags.sided_roy!=null)notes.push('You told Roy he should have the corner office.')
 if(G.flags.ally_hensley!=null)notes.push('You threw in with Roy Hensley.')
 if(G.flags.ally_frank!=null)notes.push('You and Frank agreed to stick together.')
 if(G.flags.covered_teddy!=null)notes.push('Your initials are on Teddy\'s wrong figures.')
 if(G.flags.promise_hattie!=null)notes.push('You told Mrs Greene you\'d miss a day for Harold.')
 if(G.flags.five_spot!=null)notes.push('Arthur is expecting you at the Five Spot on Thursday.')
 for(const p of G.plans)if(p.seen&&!p.done)notes.push(`Rumour: ${hintText(p,'any')}`)
 const w=G.week
 notes.push(`${cap(w.acct)}: drawings ${w.copy<30?'thin':w.copy<70?'coming along':'strong'}, model ${w.art<10?'none yet':w.art<40?'rough':'good'}.`)
 notes.push(`Presentations won ${G.you.wins}, lost ${G.you.losses}.`)
 return {people:lines,notes}
}
// Everything hidden, for testing and for the curious.
function debug(G){
 const rows=[]
 for(const id in G.npcs){
  const n=G.npcs[id]
  const f=Object.entries(n.feel).filter(([k,v])=>v>0).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k[0].toUpperCase()+k.slice(1,4)+' '+Math.round(v)).join(' ')
  rows.push(`${short(id).padEnd(10)} ${mood(n).padEnd(9)} att ${String(attitude(G,n)).padStart(4)}  dom ${dominant(G,n)||'-'}  E${Math.round(n.energy)} V${Math.round(n.val)} A${Math.round(n.anger)}  ${f}`)
 }
 const plans=G.plans.filter(p=>!p.done).map(p=>`${p.type} by ${short(p.owner)}, day ${p.days}, known by ${p.knownBy.map(short).join(', ')||'nobody'}${p.seen?', you know':''}`)
 return {rows,plans,hidden:G.hidden.slice(-14)}
}

const E={newGame,act,actions,view,notebook,debug,choose,mood,attitude,dominant,surface,clock,pass,goToBed,startTalk,OFFICE,KINDS}
if(typeof module!=='undefined')module.exports=E
root.F22=E
})(typeof window!=='undefined'?window:globalThis)
