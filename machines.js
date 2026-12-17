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

// Night run. Channel Control on 25 B: two partitions, four drives, one printer.
// Every action spends operator minutes. Output counts once it leaves the printer.
const OPS_SHIFT=420,OPS_JOBS=[
 // Name, arrives (minutes after 23.00), run minutes, reels, print minutes, due
 ['TIME OFFICE CLOSE',0,32,['TM-58'],10,60],
 ['PAYROLL WEEK 42',10,75,['PAY-1','PAY-2'],25,150],
 ['NIGHT ROSTER',30,25,['RS-3'],8,90],
 ['DISPATCH ROUTES',50,43,['DSP-6','RS-3'],12,150],
 ['PENSION VALUATION',80,112,['PEN-1','PAY-2'],30,260],
 ['STOCK LEDGER',110,50,['LED-4'],15,210],
 ['FERRY CHARTER',150,32,['DSP-6'],10,220],
 ['MAIL SORT LIST',180,38,['RS-3','LED-4'],12,280],
 ['MEDICAL COLUMNS',220,62,['MED-2','PAY-1'],18,330],
 ['TRUST TRANSFER',260,57,['PEN-1','TR-9'],18,360],
 ['CHARTER ROLL',300,50,['TR-9','MED-2'],15,400],
 ['MORNING TIME CARDS',340,32,['TM-58'],10,415]]
let ops=null
function openOps(){
 if(!ops||ops.over&&ops.closed)ops={t:0,col:0,row:0,pick:0,next:0,queue:[],parts:[null,null],
  drives:[null,null,null,null],printer:[],jam:false,printed:0,checked:false,done:[],msg:'Night run begins. Load the first deck.',over:false}
 ops.closed=false;mode='ops';arrive()
 function arrive(){
  while(ops.next<OPS_JOBS.length&&OPS_JOBS[ops.next][1]<=ops.t)ops.queue.push(OPS_JOBS[ops.next++])
 }
 ops.arrive=arrive
}
const clockAt=m=>{const h=(23+Math.floor(m/60))%24;return num(h)+'.'+num(m%60)}
const reelOn=r=>ops.drives.findIndex(d=>d&&d.reel===r)
function spend(m){
 for(let i=0;i<m&&ops.t<OPS_SHIFT;i++){
  ops.t++
  ops.parts.forEach((p,k)=>{
   if(!p||typeof p.stalled==='number')return
   if(!ops.checked&&ops.t>=200&&p.job[3].length>1){
    // One read check per night on a two-reel job. Reseat the reel to resume.
    ops.checked=true;p.stalled=reelOn(p.job[3][1])
    ops.msg='Drive '+(p.stalled+1)+' read check. Partition F'+(k+1)+' stalls.';tone(110,.3);return
   }
   if(--p.left<=0){
    p.job[3].forEach(r=>{const d=ops.drives[reelOn(r)];if(d)d.busy=false})
    ops.printer.push({job:p.job,left:p.job[4]});ops.parts[k]=null
    ops.msg=p.job[0]+' ended. Output spooled to the printer.'
   }
  })
  if(ops.printer.length&&!ops.jam){
   const head=ops.printer[0]
   if(++ops.printed%17===0){ops.jam=true;ops.msg='Printer jam. Clear the forms tractor.';tone(98,.25)}
   else if(--head.left<=0){
    ops.printer.shift();ops.done.push([head.job[0],ops.t>head.job[5]])
    ops.msg=head.job[0]+(ops.t>head.job[5]?' delivered late.':' delivered on time.')
   }
  }
  ops.arrive()
 }
 if(ops.t>=OPS_SHIFT){
  ops.over=true
  const good=ops.done.filter(d=>!d[1]).length,best=read('cc-ops-best')||0
  if(good>best)store('cc-ops-best',good)
 }
}
function opsKey(c){
 if(c==='escape'){if(ops.over)ops.closed=true;mode='play';return}
 if(ops.over){if(c==='e'){ops.closed=true;openOps()}return}
 const rows=[ops.queue.length,4,2,1][ops.col]
 if(c==='a'||c==='d'){ops.col=(ops.col+(c==='d'?1:3))%4;ops.row=0;tone(164,.05);return}
 if(c==='w'||c==='s'){if(rows)ops.row=(ops.row+(c==='s'?1:rows-1))%rows;if(ops.col===0)ops.pick=ops.row;tone(164,.05);return}
 if(c!=='e')return
 if(ops.col===0){
  const job=ops.queue[ops.row]
  if(!job){ops.msg='No decks waiting.';return}
  ops.pick=ops.row
  const slot=ops.parts.indexOf(null)
  const missing=job[3].find(r=>reelOn(r)<0)
  const held=job[3].find(r=>reelOn(r)>=0&&ops.drives[reelOn(r)].busy)
  if(slot<0)ops.msg='Both partitions are busy.'
  else if(missing)ops.msg='Mount '+missing+' first. Select a free drive.'
  else if(held)ops.msg=held+' is in use by another job.'
  else{
   job[3].forEach(r=>ops.drives[reelOn(r)].busy=true)
   ops.parts[slot]={job,left:job[2]};ops.queue.splice(ops.row,1);ops.row=0;ops.pick=0
   ops.msg='Deck read into F'+(slot+1)+'. '+job[0]+' running.'
   for(let i=0;i<5;i++)tone(i%2?196:131,.04,.03,'square',i*.05)
   spend(2)
  }
 }else if(ops.col===1){
  const d=ops.drives[ops.row],stall=ops.parts.find(p=>p&&p.stalled===ops.row)
  if(stall){delete stall.stalled;ops.msg='Reel reseated. Job resumes.';spend(3)}
  else if(d&&d.busy)ops.msg=d.reel+' is in use.'
  else if(d){ops.drives[ops.row]=null;ops.msg=d.reel+' returned to the library.';tone(150,.1);spend(2)}
  else{
   const job=ops.queue[ops.pick]
   const need=job&&job[3].find(r=>reelOn(r)<0)
   if(!need)ops.msg='The selected deck needs no more reels.'
   else{ops.drives[ops.row]={reel:need,busy:false};ops.msg=need+' threaded on drive '+(ops.row+1)+'.';tone(190,.12,.045,'triangle');spend(5)}
  }
 }else if(ops.col===2){spend(ops.row?15:5)}
 else if(ops.jam){ops.jam=false;ops.msg='Forms realigned. Printing resumes.';spend(3)}
 else ops.msg=ops.printer.length?'Printing '+ops.printer[0].job[0]+'.':'The printer is idle.'
}
function disc(cx,cy,r,c){for(let j=-r;j<=r;j++){const w=Math.round(Math.sqrt(r*r-j*j));box(cx-w,cy+j,w*2+1,1,c)}}
function opsScreen(){
 box(12,12,456,328,steel);box(12,12,456,4,red)
 print(28,28,'CHANNEL CONTROL',cream,2);right(452,32,'NIGHT RUN   '+clockAt(ops.t),gold)
 const head=(x,s,k)=>{print(x,58,s,ops.col===k?gold:mint);box(x,68,k===0?178:k===1?118:104,1,ops.col===k?gold:slate)}
 if(!ops.over){head(28,'JOB DECKS',0);head(216,'TAPE DRIVES',1);head(346,'PARTITIONS',2)}
 const hit=(x,y,w,h,col,row)=>rectHit(x,y,w,h,()=>{ops.col=col;ops.row=row;if(col===0)ops.pick=row;key('e')})
 if(ops.over){
  const good=ops.done.filter(d=>!d[1]).length
  box(28,60,424,236,ink)
  print(48,100,'06.00   SHIFT ENDS',gold,2)
  print(48,136,'DELIVERED ON TIME   '+good+' / '+OPS_JOBS.length,cream)
  print(48,154,'DELIVERED LATE   '+ops.done.filter(d=>d[1]).length,cream)
  print(48,172,'NOT DELIVERED   '+(OPS_JOBS.length-ops.done.length),cream)
  print(48,198,'BEST NIGHT   '+(read('cc-ops-best')||0)+' ON TIME',mint)
  ops.done.forEach(([n,late],i)=>print(270,96+i*14,n,late?red:mint))
  button(28,312,'E  Run another night',gold,()=>key('e'));button(369,312,'ESC  Back',mint,()=>key('escape'))
  return
 }
 ops.queue.slice(0,6).forEach((j,i)=>{
  const y=78+i*30,on=ops.col===0&&ops.row===i
  box(26,y,178,27,on?pine:i===ops.pick?'#2b3445':steel)
  print(31,y+3,j[0],on?gold:cream)
  print(31,y+15,j[3].join(' '),j[3].every(r=>reelOn(r)>=0)?mint:slate)
  right(200,y+15,'DUE '+clockAt(j[5]),ops.t+j[2]>j[5]?red:sky)
  hit(26,y,178,27,0,i)
 })
 if(!ops.queue.length)print(31,82,'Waiting for decks.',slate)
 const spin=still?0:performance.now()/240
 ops.drives.forEach((d,i)=>{
  const x=216+(i%2)*60,y=76+Math.floor(i/2)*90,on=ops.col===1&&ops.row===i
  const stalled=ops.parts.some(p=>p&&p.stalled===i)
  box(x,y,56,84,on?gold:'#c9c3b4');box(x+2,y+2,52,80,'#d9d2c2')
  for(const cy of [y+18,y+48]){
   disc(x+28,cy,12,ink);disc(x+28,cy,10,d?'#4a5468':'#2a3242')
   if(d){disc(x+28,cy,4,paper)
    const a=d.busy&&!stalled?spin*(cy>y+30?1.3:1):0
    for(let k=0;k<3;k++)box(x+28+Math.round(7*Math.cos(a+k*2.09)),cy+Math.round(7*Math.sin(a+k*2.09)),2,2,cream)}
  }
  box(x+6,y+66,44,12,ink)
  center(x+28,y+68,d?d.reel:'DRIVE '+(i+1),stalled?red:d&&d.busy?gold:mint)
  hit(x,y,56,84,1,i)
 })
 ops.parts.forEach((p,i)=>{
  const y=78+i*36
  box(346,y,108,32,ink);print(351,y+4,'F'+(i+1),gold)
  if(p){print(366,y+4,p.job[0].slice(0,14),cream)
   box(351,y+19,98,6,steel);box(351,y+19,Math.round(98*(1-p.left/p.job[2])),6,typeof p.stalled==='number'?red:mint)}
  else print(366,y+4,'FREE',slate)
 })
 ;['WAIT 5 MIN','WAIT 15 MIN'].forEach((s,i)=>{
  const y=154+i*18,on=ops.col===2&&ops.row===i
  box(346,y,108,15,on?pine:steel);print(352,y+3,s,on?gold:cream);hit(346,y,108,15,2,i)
 })
 print(346,198,'PRINTER',ops.col===3?gold:mint);box(346,208,108,1,ops.col===3?gold:slate)
 box(346,214,108,34,ops.col===3?pine:ink)
 print(351,218,ops.jam?'JAMMED':ops.printer.length?'PRINTING':'IDLE',ops.jam?red:ops.printer.length?gold:slate)
 if(ops.printer.length)print(351,232,ops.printer[0].job[0].slice(0,15),cream)
 hit(346,214,108,34,3,0)
 box(26,264,428,1,slate)
 paragraph(28,272,ops.msg,70,cream)
 right(452,272,'ON TIME '+ops.done.filter(d=>!d[1]).length+'   LATE '+ops.done.filter(d=>d[1]).length,mint)
 print(28,298,'A / D  Panel    W / S  Select    E  Operate',sky)
 button(369,316,'ESC  Leave',mint,()=>key('escape'))
}
