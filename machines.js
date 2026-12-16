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
