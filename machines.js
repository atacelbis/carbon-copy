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

// Night run on the IBM 704. One program runs at a time. Each deck comes with a
// run sheet: the reels it needs, which of them take a write ring, and the sense
// switches to set. Output goes to tape and is printed off-line on the 717.
const OPS_SHIFT=420,OPS_JOBS=[
 // Name, arrives, run minutes, reels [name, needs ring], sense switches down, print minutes, due
 ['TIME OFFICE CLOSE',0,20,[['TM-58',1]],[1],6,70],
 ['PAYROLL WEEK 42',10,36,[['PAY-1',0],['PAY-2',1]],[1,3],16,160],
 ['NIGHT ROSTER',30,13,[['RS-3',0]],[],5,110],
 ['DISPATCH ROUTES',50,20,[['DSP-6',1],['RS-3',0]],[2],8,170],
 ['PENSION VALUATION',80,40,[['PEN-1',0],['PAY-2',0]],[3,5],16,280],
 ['STOCK LEDGER',110,23,[['LED-4',1]],[],8,230],
 ['FERRY CHARTER',150,16,[['DSP-6',0]],[2,6],6,250],
 ['MAIL SORT LIST',180,16,[['RS-3',0],['LED-4',0]],[4],6,300],
 ['MEDICAL COLUMNS',220,26,[['MED-2',0],['PAY-1',0]],[3],10,340],
 ['TRUST TRANSFER',260,26,[['PEN-1',1],['TR-9',1]],[1,5],10,370],
 ['CHARTER ROLL',300,23,[['TR-9',0],['MED-2',1]],[6],8,405],
 ['MORNING TIME CARDS',340,13,[['TM-58',1]],[1],5,418]]
let ops=null
function openOps(){
 if(!ops||ops.over&&ops.closed)ops={t:0,col:0,row:0,pick:0,next:0,queue:[],run:null,switches:[0,0,0,0,0,0],
  units:[null,null,null,null,null,null],spool:[],printer:null,jam:false,printed:0,checked:false,lost:[],done:[],
  stop:'',msg:'Night run. Set up the first run sheet, then press Load Cards.',over:false}
 ops.closed=false;mode='ops';opsArrive()
}
function opsArrive(){while(ops.next<OPS_JOBS.length&&OPS_JOBS[ops.next][1]<=ops.t)ops.queue.push(OPS_JOBS[ops.next++])}
const clockAt=m=>{const h=(23+Math.floor(m/60))%24;return num(h)+'.'+num(m%60)}
const unitOf=r=>ops.units.findIndex(d=>d&&d.reel===r)
function opsEnd(job,ok,why){
 ops.run=null;ops.msg=why
 if(ok)ops.spool.push({job,left:job[5]})
 else{ops.done.push([job[0],2]);ops.stop=why}
}
function spend(m){
 for(let i=0;i<m&&ops.t<OPS_SHIFT;i++){
  ops.t++
  const r=ops.run
  if(r&&!r.held){
   if(!ops.checked&&ops.t>=190&&r.job[3].length>1){
    // One tape check per night. Reseat the reel on that unit to continue.
    ops.checked=true;r.held=unitOf(r.job[3][1][0])
    ops.stop='TAPE CHECK  UNIT '+(r.held+1);ops.msg='Tape check light on unit '+(r.held+1)+'. Reseat the reel.';tone(110,.3)
   }else if(--r.left<=0){
    r.job[3].forEach(([n])=>ops.units[unitOf(n)].busy=false)
    opsEnd(r.job,true,r.job[0]+' ended. Output tape waits for the 717.')
   }else if(r.fault&&r.job[2]-r.left>=r.fault[0]){
    r.job[3].forEach(([n])=>ops.units[unitOf(n)].busy=false)
    opsEnd(r.job,false,r.fault[1]);tone(98,.4)
   }
  }
  if(ops.printer&&!ops.jam){
   if(++ops.printed%17===0){ops.jam=true;ops.msg='The 717 has jammed. Clear the forms.';tone(98,.25)}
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
function loadCards(job){
 const missing=job[3].find(([n])=>unitOf(n)<0)
 if(ops.run){ops.msg='The 704 is running '+ops.run.job[0]+'.';return}
 if(missing){ops.msg='Mount '+missing[0]+' first. Choose a free tape unit.';return}
 ops.queue.splice(ops.queue.indexOf(job),1);ops.row=0;ops.pick=0;ops.stop=''
 job[3].forEach(([n])=>ops.units[unitOf(n)].busy=true)
 ops.run={job,left:job[2]}
 // The program runs as written. The operator's setup decides how it ends.
 const wrongSwitch=[1,2,3,4,5,6].find(s=>!!ops.switches[s-1]!==job[4].includes(s))
 const noRing=job[3].find(([n,ring])=>ring&&!ops.units[unitOf(n)].ring)
 const overRing=job[3].find(([n,ring])=>!ring&&ops.units[unitOf(n)].ring)
 if(noRing)ops.run.fault=[3,'File protect on '+noRing[0]+'. The program stopped before writing.']
 else if(wrongSwitch)ops.run.fault=[5,'Program stop 0'+(400+wrongSwitch*13)+'. Run book: check sense switch '+wrongSwitch+'.']
 else if(overRing){
  ops.lost.push(overRing[0])
  ops.run.fault=[Math.floor(job[2]/2),overRing[0]+' had its ring in. The program wrote over the master reel.']
 }else if(job[3].some(([n])=>ops.lost.includes(n)))ops.run.fault=[4,'Tape check. '+job[3].find(([n])=>ops.lost.includes(n))[0]+' no longer holds the master file.']
 ops.msg='Load Cards. '+job[0]+' is running.'
 for(let i=0;i<5;i++)tone(i%2?196:131,.04,.03,'square',i*.05)
 spend(3)
}
function opsKey(c){
 if(c==='escape'){if(ops.over)ops.closed=true;mode='play';return}
 if(ops.over){if(c==='e'){ops.closed=true;openOps()}return}
 const rows=[Math.min(5,ops.queue.length),6,8,1][ops.col]
 if(c==='a'||c==='d'){ops.col=(ops.col+(c==='d'?1:3))%4;ops.row=0;if(ops.col===0)ops.row=Math.min(ops.pick,Math.max(0,rows-1));tone(164,.05);return}
 if(c==='w'||c==='s'){if(rows)ops.row=(ops.row+(c==='s'?1:rows-1))%rows;if(ops.col===0)ops.pick=ops.row;tone(164,.05);return}
 if(c!=='e')return
 if(ops.col===0){
  const job=ops.queue[ops.row]
  if(!job){ops.msg='No decks waiting.';return}
  ops.pick=ops.row;loadCards(job)
 }else if(ops.col===1){
  const d=ops.units[ops.row]
  if(ops.run&&ops.run.held===ops.row){delete ops.run.held;ops.stop='';ops.msg='Reel reseated. Press Start. The program continues.';spend(3)}
  else if(d&&d.busy)ops.msg=d.reel+' is in use. Wait for the program to end.'
  else if(d&&!d.ring){d.ring=true;ops.msg='Write ring fitted to '+d.reel+'. File Protect light off.';tone(220,.06);spend(1)}
  else if(d){ops.units[ops.row]=null;ops.msg=d.reel+' unloaded and returned to the library.';tone(150,.1);spend(2)}
  else{
   const job=ops.queue[ops.pick]
   const need=job&&job[3].find(([n])=>unitOf(n)<0)
   if(!need)ops.msg='The selected run sheet needs no more reels.'
   else{ops.units[ops.row]={reel:need[0],ring:false,busy:false};ops.msg=need[0]+' loaded on unit '+(ops.row+1)+'. No ring. File Protect on.';tone(190,.12,.045,'triangle');spend(4)}
  }
 }else if(ops.col===2){
  if(ops.row<6){ops.switches[ops.row]^=1;tone(240,.03);ops.msg='Sense switch '+(ops.row+1)+(ops.switches[ops.row]?' down.':' up.')}
  else spend(ops.row===6?5:15)
 }else if(ops.jam){ops.jam=false;ops.msg='Forms realigned. The 717 resumes.';spend(3)}
 else if(!ops.printer&&ops.spool.length){ops.printer=ops.spool.shift();ops.msg='Output tape for '+ops.printer.job[0]+' mounted on the 717.';spend(3)}
 else ops.msg=ops.printer?'Printing '+ops.printer.job[0]+' at 150 lines a minute.':'No output tapes waiting.'
}
function disc(cx,cy,r,c){for(let j=-r;j<=r;j++){const w=Math.round(Math.sqrt(r*r-j*j));box(cx-w,cy+j,w*2+1,1,c)}}
function opsScreen(){
 box(12,12,456,328,steel);box(12,12,456,4,red)
 print(28,28,'IBM 704',cream,2);print(110,33,'MACHINE ROOM',mint);right(452,32,'NIGHT RUN   '+clockAt(ops.t),gold)
 const head=(x,w,s,k)=>{print(x,56,s,ops.col===k?gold:mint);box(x,66,w,1,ops.col===k?gold:slate)}
 const hit=(x,y,w,h,col,row)=>rectHit(x,y,w,h,()=>{ops.col=col;ops.row=row;if(col===0)ops.pick=row;key('e')})
 if(ops.over){
  const good=ops.done.filter(d=>!d[1]).length
  box(28,48,424,248,ink)
  print(48,62,'06.00   SHIFT ENDS',gold,2)
  print(48,98,'SENT UP ON TIME   '+good+' / '+OPS_JOBS.length,cream)
  print(48,116,'LATE   '+ops.done.filter(d=>d[1]===1).length,cream)
  print(48,134,'STOPPED   '+ops.done.filter(d=>d[1]===2).length,cream)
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
  print(31,y+12,j[3].length+(j[3].length>1?' REELS':' REEL'),slate)
  hit(26,y,158,22,0,i)
 })
 if(!ops.queue.length)print(31,78,'Waiting for decks.',slate)
 // The selected run sheet, as the operator would read it from the clipboard.
 const sheet=ops.queue[ops.pick]
 box(26,202,158,56,paper)
 if(sheet){
  print(31,205,'RUN SHEET',rust)
  sheet[3].forEach(([n,ring],i)=>{
   const u=unitOf(n),ok=u>=0&&ops.units[u].ring===!!ring
   print(31,217+i*11,n,ink);print(72,217+i*11,ring?'RING IN':'NO RING',ring?rust:pine)
   print(130,217+i*11,u<0?'--':'UNIT '+(u+1),ok?pine:u<0?slate:red)
  })
  print(31,246,'SW DOWN  '+(sheet[4].length?sheet[4].join(' '):'NONE'),ink)
 }else print(31,205,'No run sheet.',slate)
 const spin=still?0:performance.now()/240
 ops.units.forEach((d,i)=>{
  const x=196+(i%3)*44,y=72+Math.floor(i/3)*94,on=ops.col===1&&ops.row===i
  const held=ops.run&&ops.run.held===i
  box(x,y,42,90,on?gold:'#c9c3b4');box(x+2,y+2,38,86,'#d9d2c2')
  for(const cy of [y+15,y+39]){
   disc(x+21,cy,10,ink);disc(x+21,cy,8,d?'#4a5468':'#2a3242')
   if(d){disc(x+21,cy,3,paper)
    const a=d.busy&&!held?spin*(cy>y+25?1.3:1):0
    for(let k=0;k<3;k++)box(x+21+Math.round(5*Math.cos(a+k*2.09)),cy+Math.round(5*Math.sin(a+k*2.09)),2,2,cream)}
  }
  box(x+4,y+54,34,9,d&&!d.ring?red:'#8c8478');center(x+21,y+55,'F P',d&&!d.ring?cream:'#b9b2a4')
  box(x+3,y+66,36,20,ink)
  center(x+21,y+68,d?d.reel:'UNIT '+(i+1),held?red:d&&d.busy?gold:mint)
  center(x+21,y+77,d&&d.ring?'RING':'',gold)
  hit(x,y,42,90,1,i)
 })
 const r=ops.run
 box(340,72,112,34,ink)
 print(345,75,r?r.job[0].slice(0,15):'READY',r?cream:mint)
 if(r){box(345,90,102,5,steel);box(345,90,Math.round(102*(1-r.left/r.job[2])),5,r.held!==undefined?red:mint)}
 box(345,98,5,4,ops.stop?red:'#3b3030');print(353,97,ops.stop?'PROGRAM STOP':'AUTOMATIC',ops.stop?red:r?gold:slate)
 ops.switches.forEach((s,i)=>{
  const x=342+i*18,on=ops.col===2&&ops.row===i
  box(x,112,15,30,on?gold:'#c9c3b4');box(x+2,114,11,26,'#e6dfcf')
  box(x+4,s?126:116,7,12,ink);center(x+8,145,String(i+1),on?gold:mint)
  hit(x,112,15,42,2,i)
 })
 ;['WAIT 5 MIN','WAIT 15 MIN'].forEach((s,i)=>{
  const y=160+i*17,on=ops.col===2&&ops.row===6+i
  box(340,y,112,14,on?pine:ink);print(346,y+3,s,on?gold:cream);hit(340,y,112,14,2,6+i)
 })
 print(340,200,'717 PRINTER',ops.col===3?gold:mint);box(340,210,112,1,ops.col===3?gold:slate)
 box(340,214,112,44,ops.col===3?pine:ink)
 print(345,218,ops.jam?'JAMMED':ops.printer?'PRINTING':'IDLE',ops.jam?red:ops.printer?gold:slate)
 if(ops.printer)print(345,230,ops.printer.job[0].slice(0,15),cream)
 print(345,244,ops.spool.length+' TAPE'+(ops.spool.length===1?'':'S')+' WAITING',ops.spool.length?gold:slate)
 hit(340,214,112,44,3,0)
 box(26,264,428,1,slate)
 paragraph(28,270,ops.msg,70,cream)
 right(452,296,'ON TIME '+ops.done.filter(d=>!d[1]).length+'   LATE '+ops.done.filter(d=>d[1]===1).length+'   STOPPED '+ops.done.filter(d=>d[1]===2).length,mint)
 print(28,296,'A / D  Panel    W / S  Select    E  Operate',sky)
 button(369,316,'ESC  Leave',mint,()=>key('escape'))
}
