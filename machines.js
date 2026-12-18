// The colour bar and the punched rows both identify a physical card.
function cardReader(){
 const [,label,request]=world.readers[room.index]
 const deck=cards(),id=deck[selected],item=world.items[id]
 box(24,21,432,310,steel)
 box(24,21,432,5,red)
 print(46,43,label,cream,2)
 right(436,48,'INPUT / '+num(room.f),mint)
 paragraph(46,73,request,63,paper)
 box(82,106,316,106,ink)
 for(const u of [84,390])for(let i=109;i<209;i+=7)box(u,i,6,2,slate)
 box(101,111,278,95,paper)
 for(let i=0;i<11;i++)box(101,111+i,11-i,1,ink)
 const bar=({2:slate,4:rust,20:'#457793',30:'#bd8e45',40:'#fffced',49:pine,133:ink})[id]
 box(117,117,253,10,bar)
 print(118,135,item.toUpperCase(),ink)
 right(370,135,'M / '+(id===133?'TEST':num(id)),pine)
 for(let col=0;col<50;col++){
  const row=((col+id)*31^(id+col*col))%7
  for(let j=0;j<7;j++)box(118+col*5,150+j*6,2,4,row===j?ink:'#c6cdbd')
 }
 print(118,195,'01      10       20      30      40     50',slate)
 center(240,227,'CARD '+(selected+1)+' OF '+deck.length,gold)
 center(240,247,error||'Select a card from the field book.',error?red:mint)
 button(48,276,'A  Previous',cream,()=>key('a'))
 button(204,276,'E  Insert',gold,()=>key('e'))
 button(380,276,'D  Next',cream,()=>key('d'))
 button(48,302,'M  Notebook',mint,()=>key('m'))
 button(369,302,'ESC  Back',mint,()=>key('escape'))
}
function microfilm(){
 const [id,label,caption]=world.film[filmPos]
 box(20,18,440,316,steel)
 print(39,37,'DOCUMENT CAMERA',cream,2)
 right(441,41,'ROLL 12  /  '+id,gold)
 box(33,64,414,151,'#0d1c22')
 for(let i=40;i<440;i+=16)for(const j of [69,204])box(i,j,9,6,slate)
 box(81,80,318,119,'#a7c4b2')
 for(let j=86;j<197;j+=10)rule(85,j,307,'#a1bead')
 print(97,90,'M.R.L.  /  '+id,pine)
 print(269,90,'OCT 1958   REV. '+(id-85),pine)
 function block(u,v,w,s){
  box(u,v,w,24,ink);box(u+1,v+1,w-2,22,'#b5cfb9')
  center(u+w/2,v+8,s,ink)
 }
 block(96,130,93,'PREDICTION')
 block(288,112,95,'PAYROLL')
 block(288,161,95,label)
 rule(189,141,45,ink);box(234,124,1,18,ink);rule(234,124,54,ink)
 if(id===88){
  box(233,140,3,34,rust);box(234,172,54,3,rust)
  for(let j=0;j<6;j++)box(287-j,173-j,1,j*2+1,rust)
  print(97,171,'E.V.  /  APPROVED',rust)
 }else print(97,171,'DRAWING '+id+'-B',slate)
 paragraph(44,227,error||caption,64,error?gold:cream)
 button(45,273,'A  Rewind',mint,()=>key('a'))
 button(183,273,id===88?'E  Copy amendment':'E  Check diagram',gold,()=>key('e'))
 button(369,273,'D  Advance',mint,()=>key('d'))
 button(45,305,'M  Notebook',mint,()=>key('m'));button(369,305,'ESC  Back',mint,()=>key('escape'))
}

// Night run on the IBM 704, following the 1955 Manual of Operation. One program
// runs at a time. Each deck comes with a run sheet naming its reels, which of them
// take a write ring and which sense switches must be down.
//   727 tape unit:  thread reel (fit ring) -> LOAD-REWIND -> START = READY -> UNLOAD
//   console:        RESET -> LOAD CARDS -> program stop 00002 -> START -> END OF JOB 77777
// Output goes to tape and is printed off-line on the 717.
const OPS_SHIFT=420,OPS_JOBS=[
 // Name, arrives, run minutes, reels [name, needs ring], sense switches down, print minutes, due
 ['TIME OFFICE CLOSE',0,18,[['TM-58',1]],[1],6,70],
 ['PAYROLL WEEK 42',10,33,[['PAY-1',0],['PAY-2',1]],[1,3],16,160],
 ['NIGHT ROSTER',30,12,[['RS-3',0]],[],5,110],
 ['DISPATCH ROUTES',50,18,[['DSP-6',1],['RS-3',0]],[2],8,170],
 ['PENSION VALUATION',80,37,[['PEN-1',0],['PAY-2',0]],[3,5],16,280],
 ['STOCK LEDGER',110,22,[['LED-4',1]],[],8,230],
 ['FERRY CHARTER',150,15,[['DSP-6',0]],[2,6],6,250],
 ['MAIL SORT LIST',180,15,[['RS-3',0],['LED-4',0]],[4],6,300],
 ['MEDICAL COLUMNS',220,24,[['MED-2',0],['PAY-1',0]],[3],10,340],
 ['TRUST TRANSFER',260,24,[['PEN-1',1],['TR-9',1]],[1,5],10,370],
 ['CHARTER ROLL',300,22,[['TR-9',0],['MED-2',1]],[6],8,405],
 ['MORNING TIME CARDS',340,12,[['TM-58',1]],[1],5,418]]
// Console rows: six sense switches, then the keys and the clock.
const OPS_KEYS=['RESET','LOAD CARDS','START','WAIT 5 MIN','WAIT 15 MIN']
let ops=null
function openOps(solo=false){
 if(!ops||ops.over&&ops.closed||solo!==!!ops.solo)ops={t:0,col:0,row:0,pick:0,next:0,queue:[],hopper:null,
  cpu:{state:'idle',job:null,left:0,addr:0},cleared:false,stops:0,switches:[0,0,0,0,0,0],
  units:[null,null,null,null,null,null],spool:[],printer:null,jam:false,printed:0,checked:false,lost:[],done:[],
  msg:'Night run. Put the first deck in the card reader and set up its tapes.',over:false,solo,
  tut:solo&&!read('cc-ops-tutored')?0:-1}
 ops.closed=false;mode='ops';opsArrive()
}
function operate(){ops=null;room=null;openOps(true)}
function opsArrive(){while(ops.next<OPS_JOBS.length&&OPS_JOBS[ops.next][1]<=ops.t)ops.queue.push(OPS_JOBS[ops.next++])}
const clockAt=m=>{const h=(23+Math.floor(m/60))%24;return num(h)+'.'+num(m%60)}
const unitOf=r=>ops.units.findIndex(d=>d&&d.reel===r)
const octal=n=>n.toString(8).padStart(5,'0')
function opsStop(addr,why){ops.cpu.addr=addr;ops.msg=why;tone(98,.3)}
// A stopped or abandoned job goes back on the shelf to be run again.
function opsShelve(job){ops.stops++;ops.queue.push(job);ops.queue.sort((a,b)=>OPS_JOBS.indexOf(a)-OPS_JOBS.indexOf(b))}
function opsFail(why,addr){
 const c=ops.cpu
 c.job[3].forEach(([n])=>{const u=ops.units[unitOf(n)];if(u)u.busy=false})
 opsShelve(c.job);c.state='stopped';opsStop(addr,why)
}
function spend(m){
 for(let i=0;i<m&&ops.t<OPS_SHIFT;i++){
  // The clock stands still during the tutorial.
  if(ops.tut<0)ops.t++
  const c=ops.cpu
  if(c.state==='running'){
   c.addr=(c.addr*5+347)%32768
   if(!ops.checked&&ops.tut<0&&ops.t>=190&&c.job[3].length>1){
    // One tape check per night. The unit drops out of ready; reload it and press Start.
    ops.checked=true
    const u=unitOf(c.job[3][1][0]);ops.units[u].stage='loaded';c.state='check';c.unit=u
    opsStop(0o1012,'Tape check on unit '+(u+1)+'. Press Load-Rewind and Start on the unit, then Start on the console.')
   }else if(--c.left<=0){
    c.job[3].forEach(([n])=>ops.units[unitOf(n)].busy=false)
    ops.spool.push({job:c.job,left:c.job[5]});c.state='done'
    opsStop(0o77777,'End of job. '+c.job[0]+' is on the output tape for the 717. Press Reset before the next deck.')
   }else if(c.fault&&c.job[2]-c.left>=c.fault[0])opsFail(c.fault[1],c.fault[2])
  }
  if(ops.printer&&!ops.jam){
   if(++ops.printed%17===0&&ops.tut<0){ops.jam=true;ops.msg='The 717 has jammed. Clear the forms.';tone(98,.25)}
   else if(--ops.printer.left<=0){
    const job=ops.printer.job,late=ops.t>job[6]
    ops.done.push([job[0],late?1:0]);ops.printer=null
    ops.msg=job[0]+(late?' printed late.':' printed and sent up on time.')
   }
  }
  opsArrive()
 }
 if(ops.t>=OPS_SHIFT){
  ops.over=true
  const good=ops.done.filter(d=>!d[1]).length,best=read('cc-ops-best')||0
  if(good>best)store('cc-ops-best',good)
 }
}
function consoleKey(k){
 const c=ops.cpu
 if(k==='RESET'){
  if(c.state==='running'||c.state==='loaded'||c.state==='check'){
   const job=c.job;c.job[3].forEach(([n])=>{const u=ops.units[unitOf(n)];if(u)u.busy=false})
   opsShelve(job);ops.msg='Reset. '+job[0]+' was abandoned. Its deck goes back with the run sheets.'
  }else ops.msg='Reset. Registers cleared. The 704 is ready for Load Cards.'
  Object.assign(c,{state:'idle',job:null,addr:0,fault:null});ops.cleared=true;tone(150,.05);return
 }
 if(k==='LOAD CARDS'){
  const job=ops.hopper
  if(!job){ops.msg='The card reader hopper is empty. Choose a run sheet first.';return}
  if(c.state!=='idle'||!ops.cleared){ops.msg='Press Reset before Load Cards.';return}
  const missing=job[3].find(([n])=>unitOf(n)<0||ops.units[unitOf(n)].stage!=='ready')
  if(missing){ops.msg=missing[0]+(unitOf(missing[0])<0?' is not mounted.':' is mounted but its unit is not ready.');return}
  ops.hopper=null;ops.cleared=false
  job[3].forEach(([n])=>ops.units[unitOf(n)].busy=true)
  Object.assign(c,{state:'loaded',job,left:job[2],addr:2,fault:null})
  for(let i=0;i<5;i++)tone(i%2?196:131,.04,.03,'square',i*.05)
  ops.msg='The 711 reads the deck. Program stop at 00002. Check the sense switches, then press Start.'
  spend(1);return
 }
 if(k==='START'){
  if(c.state==='check'){
   if(ops.units[c.unit].stage!=='ready'){ops.msg='Unit '+(c.unit+1)+' is not ready yet.';return}
   c.state='running';ops.msg='Running again.';return
  }
  if(c.state!=='loaded'){ops.msg=c.state==='running'?'The program is already running.':'Nothing is loaded.';return}
  const job=c.job
  // The program runs as written. The operator's setup decides how it ends.
  const wrongSwitch=[1,2,3,4,5,6].find(s=>!!ops.switches[s-1]!==job[4].includes(s))
  const noRing=job[3].find(([n,ring])=>ring&&!ops.units[unitOf(n)].ring)
  const overRing=job[3].find(([n,ring])=>!ring&&ops.units[unitOf(n)].ring)
  const gone=job[3].find(([n])=>ops.lost.includes(n))
  if(noRing)c.fault=[2,'File protect on '+noRing[0]+'. The program stopped before writing.',0o1205]
  else if(wrongSwitch)c.fault=[4,'Program stop. The run book says stop '+octal(0o400+wrongSwitch*0o11)+' means sense switch '+wrongSwitch+' is set wrong.',0o400+wrongSwitch*0o11]
  else if(overRing){ops.lost.push(overRing[0]);c.fault=[Math.floor(job[2]/2),overRing[0]+' had its ring in. The program wrote over the master reel.',0o3301]}
  else if(gone)c.fault=[3,'Tape check. '+gone[0]+' no longer holds the master file.',0o1012]
  c.state='running';ops.msg=job[0]+' is running.'
 }
}
function unitKey(i){
 const d=ops.units[i],c=ops.cpu
 if(!d){
  const job=ops.hopper||ops.queue[ops.pick]
  const need=job&&job[3].find(([n])=>unitOf(n)<0)
  if(!need){ops.msg='The current run sheet needs no more reels.';return}
  ops.units[i]={reel:need[0],ring:false,stage:'mounted',busy:false}
  ops.msg=need[0]+' threaded on unit '+(i+1)+'. No ring: File Protect is lit. Fit the ring now if the sheet says so.'
  tone(190,.12,.045,'triangle');spend(3);return
 }
 if(d.stage==='mounted'){d.stage='loaded';ops.msg='Load-Rewind. The tape drops into the vacuum columns and finds the load point.';tone(120,.2,.04,'triangle');spend(1);return}
 if(d.stage==='loaded'){d.stage='ready';ops.msg='Start. Unit '+(i+1)+' is ready.';tone(260,.05);return}
 if(d.busy){ops.msg=d.reel+' is in use. Wait for the end of the job.';return}
 ops.units[i]=null;ops.msg=d.reel+' rewound, unloaded and returned to the library.';tone(150,.1);spend(2)
}
function ringKey(i){
 const d=ops.units[i]
 if(!d){ops.msg='No reel on unit '+(i+1)+'.';return}
 if(d.stage!=='mounted'){ops.msg='The ring can only be changed before Load-Rewind. Unload the reel first.';return}
 d.ring=!d.ring;tone(220,.06)
 ops.msg=d.ring?'Write ring fitted to '+d.reel+'. File Protect goes out.':'Ring removed from '+d.reel+'. File Protect is lit.';spend(1)
}
function opsKey(c){
 if(c==='escape'){if(ops.over)ops.closed=true;mode=ops.solo?'title':'play';return}
 if(c==='c'){ops.book=!ops.book;return}
 if(ops.book){if(c==='e')ops.book=false;return}
 if(c==='t'&&ops.solo){ops.tut=0;[ops.col,ops.row]=OPS_TUTORIAL[0];ops.msg='Tutorial restarted. The clock is stopped.';return}
 if(ops.over){if(c==='e'){ops.closed=true;openOps(ops.solo)}return}
 const rows=[Math.min(5,ops.queue.length),6,11,1][ops.col]
 if(c==='a'||c==='d'){ops.col=(ops.col+(c==='d'?1:3))%4;ops.row=0;if(ops.col===0)ops.row=Math.min(ops.pick,Math.max(0,rows-1));tone(164,.05);return}
 if(c==='w'||c==='s'){if(rows)ops.row=(ops.row+(c==='s'?1:rows-1))%rows;if(ops.col===0)ops.pick=ops.row;tone(164,.05);return}
 // In the tutorial only the highlighted control works, so a step cannot be skipped.
 if(ops.tut>=0&&(c==='e'||c==='r')){
  const [tc,tr]=OPS_TUTORIAL[ops.tut],want=ops.tut===2?'r':'e'
  if(ops.col!==tc||ops.row!==tr||c!==want){ops.msg=c==='e'&&want==='r'?'Press R, not E, to fit the ring.':'Follow the highlighted step.';tone(98,.08);return}
 }
 if(c==='r'&&ops.col===1){ringKey(ops.row);opsTutor();return}
 if(c!=='e')return
 if(ops.col===0){
  const job=ops.queue[ops.row]
  if(!job){ops.msg='No decks waiting.'}
  else if(ops.hopper===job){ops.hopper=null;ops.msg=job[0]+' taken back out of the hopper.'}
  else{
   ops.pick=ops.row
   if(ops.hopper)ops.msg=ops.hopper[0]+' goes back on the shelf. '
   else ops.msg=''
   ops.hopper=job;ops.msg+=job[0]+' is in the 711 hopper. Set up its tapes.';spend(1)
  }
 }else if(ops.col===1)unitKey(ops.row)
 else if(ops.col===2){
  if(ops.row<6){ops.switches[ops.row]^=1;tone(240,.03);ops.msg='Sense switch '+(ops.row+1)+(ops.switches[ops.row]?' down (on).':' up (off).')}
  else{
   const k=OPS_KEYS[ops.row-6]
   if(k.startsWith('WAIT'))spend(k==='WAIT 5 MIN'?5:15);else consoleKey(k)
  }
 }else if(ops.jam){ops.jam=false;ops.msg='Forms realigned. The 717 resumes.';spend(3)}
 else if(!ops.printer&&ops.spool.length){ops.printer=ops.spool.shift();ops.msg='Output tape for '+ops.printer.job[0]+' mounted on the 717.';spend(3)}
 else ops.msg=ops.printer?'Printing '+ops.printer.job[0]+' at 150 lines a minute.':'No output tapes waiting.'
 // Jobs leave the queue once they are loaded.
 if(ops.cpu.job&&ops.cpu.state!=='stopped'&&ops.queue.includes(ops.cpu.job)){ops.queue.splice(ops.queue.indexOf(ops.cpu.job),1);ops.pick=0;if(ops.col===0)ops.row=0}
 opsTutor()
}
// Guided first job. Each step names the control to use and when it is done.
// The stop code book kept by the console, as in the programmers' run books.
const OPS_CODES=[
 ['00002','Program loaded','The deck is read in and the 704 waits. Check the switches, then press START.'],
 ['77777','End of job','Output is on tape. Print it on the 717, unload the reels, press RESET.'],
 ['00411','Sense switch 1 wrong','00411 to 00466: the last two digits are 11 times the switch number. Compare the switches with the run sheet.'],
 ['01205','File protect','An output reel has no write ring. Unload it, fit the ring with R, load it again.'],
 ['01012','Tape check','A reel dropped out of ready. Press Load-Rewind and Start on the unit, then START. If a master was lost, the job cannot run.'],
 ['03301','Master overwritten','A master reel was loaded with its ring in. That reel is lost for the night.']]
const OPS_TUTORIAL=[
 [0,0,'Run sheets arrive on the left. Press E on TIME OFFICE CLOSE to put its deck in the card reader hopper.',()=>ops.hopper||ops.cpu.job],
 [1,0,'The sheet needs reel TM-58. Press E on unit 1 to thread it.',()=>unitOf('TM-58')>=0],
 [1,0,'TM-58 says RING IN: the program writes to it. Press R to fit the write ring. File Protect goes out.',()=>ops.units[unitOf('TM-58')]?.ring],
 [1,0,'Press E for Load-Rewind. The tape loads into the vacuum columns and finds the load point.',()=>['loaded','ready'].includes(ops.units[unitOf('TM-58')]?.stage)],
 [1,0,'Press E for Start. The unit is now ready.',()=>ops.units[unitOf('TM-58')]?.stage==='ready'],
 [2,0,'The sheet says sense switch 1 down. Press E on switch 1.',()=>ops.switches[0]],
 [2,6,'Press Reset to clear the registers.',()=>ops.cleared||ops.cpu.job],
 [2,7,'Press Load Cards. The 704 reads the self-loading deck from the 711.',()=>ops.cpu.job],
 [2,8,'The program stopped at 00002 so you can check the switches. Press Start.',()=>['running','done'].includes(ops.cpu.state)],
 [2,10,'The job is running. Wait until the End of Job stop, 77777.',()=>ops.cpu.state==='done'||ops.spool.length||ops.printer],
 [3,0,'The output is on tape. Press E on the 717 to mount the output tape and print it.',()=>ops.printer||ops.done.length],
 [1,0,'Unload TM-58 so the unit is free: press E on its unit.',()=>unitOf('TM-58')<0],
 [2,6,'That is a whole job. Press Reset before the next deck. The rest of the night is yours.',()=>ops.cpu.state==='idle'&&ops.cleared]]
function opsTutor(){
 if(ops.tut<0)return
 const was=ops.tut
 while(ops.tut<OPS_TUTORIAL.length&&OPS_TUTORIAL[ops.tut][3]())ops.tut++
 // Move the cursor to the next control so E does the right thing.
 if(ops.tut!==was&&ops.tut<OPS_TUTORIAL.length){[ops.col,ops.row]=OPS_TUTORIAL[ops.tut];if(ops.col===0)ops.pick=ops.row}
 if(ops.tut>=OPS_TUTORIAL.length){ops.tut=-1;store('cc-ops-tutored',true);ops.msg='Tutorial complete. The clock starts now. Press T to see it again, C for the code book.'}
}
function disc(cx,cy,r,c){for(let j=-r;j<=r;j++){const w=Math.round(Math.sqrt(r*r-j*j));box(cx-w,cy+j,w*2+1,1,c)}}
function opsScreen(){
 box(12,12,456,328,steel);box(12,12,456,4,red)
 print(28,28,'IBM 704',cream,2);print(110,33,ops.solo?'OPERATOR':'MACHINE ROOM',mint);right(452,32,ops.tut>=0?'TUTORIAL   CLOCK STOPPED':'NIGHT RUN   '+clockAt(ops.t),gold)
 const head=(x,w,s,k)=>{print(x,56,s,ops.col===k?gold:mint);box(x,66,w,1,ops.col===k?gold:slate)}
 const rects={}
 const hit=(x,y,w,h,col,row)=>{rects[col+','+row]=[x,y,w,h];rectHit(x,y,w,h,()=>{ops.col=col;ops.row=row;if(col===0)ops.pick=row;key('e')})}
 if(ops.over){
  const good=ops.done.filter(d=>!d[1]).length
  box(28,48,424,248,ink)
  print(48,62,'06.00   SHIFT ENDS',gold,2)
  print(48,98,'SENT UP ON TIME   '+good+' / '+OPS_JOBS.length,cream)
  print(48,116,'LATE   '+ops.done.filter(d=>d[1]===1).length,cream)
  print(48,134,'PROGRAM STOPS   '+ops.stops,cream)
  print(48,152,'NOT RUN   '+(OPS_JOBS.length-ops.done.length),cream)
  if(ops.lost.length)print(48,176,'MASTERS LOST   '+ops.lost.join(' '),red)
  print(48,200,'BEST NIGHT   '+(read('cc-ops-best')||0)+' ON TIME',mint)
  ops.done.forEach(([n,k],i)=>print(270,98+i*14,n,[mint,gold,red][k]))
  button(28,312,'E  Run another night',gold,()=>key('e'));button(369,312,'ESC  Back',mint,()=>key('escape'))
  return
 }
 head(28,156,'RUN SHEETS',0);head(196,132,'727 TAPE UNITS',1);head(340,112,'CONSOLE',2)
 ops.queue.slice(0,5).forEach((j,i)=>{
  const y=74+i*25,on=ops.col===0&&ops.row===i
  box(26,y,158,22,on?pine:i===ops.pick?'#2b3445':steel)
  print(31,y+2,j[0],on?gold:cream)
  right(180,y+12,'DUE '+clockAt(j[6]),ops.t+j[2]+j[5]>j[6]?red:sky)
  print(31,y+12,ops.hopper===j?'IN HOPPER':j[3].length+(j[3].length>1?' REELS':' REEL'),ops.hopper===j?gold:slate)
  hit(26,y,158,22,0,i)
 })
 if(!ops.queue.length)print(31,78,'Waiting for decks.',slate)
 // The selected run sheet, as the operator would read it from the clipboard.
 const sheet=ops.hopper||ops.queue[ops.pick]
 box(26,202,158,56,paper)
 if(sheet){
  print(31,205,ops.hopper?'IN HOPPER':'RUN SHEET',rust)
  sheet[3].forEach(([n,ring],i)=>{
   const u=unitOf(n),d=ops.units[u],ok=d&&d.ring===!!ring&&d.stage==='ready'
   print(31,217+i*11,n,ink);print(72,217+i*11,ring?'RING IN':'NO RING',ring?rust:pine)
   print(130,217+i*11,u<0?'--':'U'+(u+1)+' '+(d.stage==='ready'?'RDY':d.stage==='loaded'?'LDD':'HUB'),ok?pine:u<0?slate:d.ring!==!!ring?red:gold)
  })
  print(31,246,'SW DOWN  '+(sheet[4].length?sheet[4].join(' '):'NONE'),ink)
 }else print(31,205,'No run sheet.',slate)
 const spin=still?0:performance.now()/240
 ops.units.forEach((d,i)=>{
  const x=196+(i%3)*44,y=72+Math.floor(i/3)*94,on=ops.col===1&&ops.row===i
  box(x,y,42,90,on?gold:'#c9c3b4');box(x+2,y+2,38,86,'#d9d2c2')
  for(const cy of [y+14,y+36]){
   disc(x+21,cy,10,ink);disc(x+21,cy,8,d?'#4a5468':'#2a3242')
   if(d){disc(x+21,cy,3,paper)
    const a=d.busy&&ops.cpu.state==='running'?spin*(cy>y+25?1.3:1):0
    for(let k=0;k<3;k++)box(x+21+Math.round(5*Math.cos(a+k*2.09)),cy+Math.round(5*Math.sin(a+k*2.09)),2,2,cream)}
  }
  // Panel lights: Select, Ready, File Protect, after figure 20 of the manual.
  const lamp=(lx,on,c,s)=>{box(lx,y+49,12,7,on?c:'#8c8478');center(lx+6,y+50,s,on?ink:'#b9b2a4')}
  lamp(x+3,d&&d.busy&&ops.cpu.state==='running',gold,'S');lamp(x+15,d&&d.stage==='ready',mint,'R');lamp(x+27,d&&!d.ring,red,'F')
  box(x+3,y+59,36,28,ink)
  center(x+21,y+61,d?d.reel:'UNIT '+(i+1),d&&d.busy?gold:mint)
  center(x+21,y+70,d?{mounted:'HUB',loaded:'LOADED',ready:'READY'}[d.stage]:'',d&&d.stage==='ready'?mint:slate)
  center(x+21,y+79,d&&d.ring?'RING':'',gold)
  hit(x,y,42,90,1,i)
  if(d&&d.stage==='mounted')rectHit(x+3,y+77,36,10,()=>{ops.col=1;ops.row=i;key('r')})
 })
 const c=ops.cpu
 box(340,72,112,34,ink)
 print(345,75,c.job?c.job[0].slice(0,15):ops.hopper?'HOPPER  '+ops.hopper[0].slice(0,7):'READY',c.job?cream:mint)
 // Instruction counter lights, octal. Lit while running and frozen at a stop.
 const addr=c.state==='running'&&!still?(c.addr+Math.floor(performance.now()/90))%32768:c.addr
 for(let b=0;b<15;b++)box(345+b*7,88,5,4,addr>>(14-b)&1?(c.state==='running'?gold:red):'#3b3030')
 const stopped=['loaded','done','stopped','check'].includes(c.state)
 box(345,96,5,5,stopped?red:'#3b3030');print(353,95,stopped?'STOP '+octal(c.addr):c.state==='running'?'AUTOMATIC':'MANUAL',stopped?red:c.state==='running'?gold:slate)
 ops.switches.forEach((s,i)=>{
  const x=342+i*18,on=ops.col===2&&ops.row===i
  box(x,110,15,26,on?gold:'#c9c3b4');box(x+2,112,11,22,'#e6dfcf')
  box(x+4,s?122:114,7,10,ink);center(x+8,139,String(i+1),on?gold:mint)
  hit(x,110,15,36,2,i)
 })
 ;[['RESET',342,34],['LOAD',378,36],['START',416,36]].forEach(([s,x,w],i)=>{
  const on=ops.col===2&&ops.row===6+i
  box(x,150,w,14,on?gold:i===2?'#4f6b52':i===1?'#6b5a3f':'#5b3f3f');center(x+w/2,153,s,on?ink:cream);hit(x,150,w,14,2,6+i)
 })
 ;['WAIT 5 MIN','WAIT 15 MIN'].forEach((s,i)=>{
  const y=168+i*14,on=ops.col===2&&ops.row===9+i
  box(340,y,112,12,on?pine:ink);print(346,y+2,s,on?gold:cream);hit(340,y,112,12,2,9+i)
 })
 print(340,200,'717 PRINTER',ops.col===3?gold:mint);box(340,210,112,1,ops.col===3?gold:slate)
 box(340,214,112,44,ops.col===3?pine:ink)
 print(345,218,ops.jam?'JAMMED':ops.printer?'PRINTING':'IDLE',ops.jam?red:ops.printer?gold:slate)
 if(ops.printer)print(345,230,ops.printer.job[0].slice(0,15),cream)
 print(345,244,ops.spool.length+' TAPE'+(ops.spool.length===1?'':'S')+' WAITING',ops.spool.length?gold:slate)
 hit(340,214,112,44,3,0)
 box(26,264,428,1,slate)
 if(ops.tut>=0){
  const [col,row,text]=OPS_TUTORIAL[ops.tut],r=rects[col+','+row]
  if(r&&(still||Math.floor(performance.now()/400)%2)){
   const [hx,hy,hw,hh]=r
   box(hx-2,hy-2,hw+4,2,gold);box(hx-2,hy+hh,hw+4,2,gold);box(hx-2,hy,2,hh,gold);box(hx+hw,hy,2,hh,gold)
  }
  if(r){const [hx,hy,hw]=r;box(hx+hw/2-3,hy-9,7,2,gold);box(hx+hw/2-2,hy-7,5,2,gold);box(hx+hw/2-1,hy-5,3,2,gold)}
  box(26,268,428,40,'#3a3524')
  print(31,271,'TUTORIAL  '+(ops.tut+1)+' / '+OPS_TUTORIAL.length,gold)
  paragraph(31,283,text,72,cream)
  if(ops.msg)print(28,316,ops.msg.length>52?ops.msg.slice(0,51)+'...':ops.msg,mint)
 }else{
  paragraph(28,270,ops.msg,70,cream)
  right(452,296,'ON TIME '+ops.done.filter(d=>!d[1]).length+'   LATE '+ops.done.filter(d=>d[1]===1).length+'   STOPS '+ops.stops,mint)
 }
 if(ops.tut<0)print(28,316,'A/D Panel  W/S Select  E Operate  R Ring'+(ops.solo?'  T Tutor':''),sky)
 button(200,28,'C  Code book',gold,()=>key('c'))
 button(392,316,'ESC  Leave',mint,()=>key('escape'))
 if(ops.book){
  box(28,48,424,262,paper);box(28,48,424,3,rust)
  print(40,56,'STOP CODE BOOK',rust,2)
  const at=ops.cpu.addr&&['loaded','done','stopped','check'].includes(ops.cpu.state)?octal(ops.cpu.addr):''
  if(at)right(440,60,'CONSOLE SHOWS '+at,red)
  OPS_CODES.forEach(([code,name,text],i)=>{
   const y=82+i*36,on=code===at||(code==='00411'&&at>='00411'&&at<='00466')
   if(on)box(34,y-3,412,34,'#eadbb4')
   print(40,y,code,on?red:rust);print(86,y,name.toUpperCase(),ink);paragraph(86,y+10,text,60,'#4a4438',9)
  })
  button(40,292,'C or E  Close',rust,()=>key('c'))
 }
}
