// Car 01 travels with the player. Save and map the landing, since the car
// has no permanent address in the tower and can serve every storey.
let landingSpot,elevationView=false
function boardLift(){
 startPhase()
 landingSpot=[x,y]
 const f=room.f
 room={id:400+f,f,index:f,car:true,name:'Car 01',w:1,h:1,blocked:[],points:[],objs:[],walls:[]}
 x=y=0
 mode='lift';elevationView=false;chime()
}
function leaveLift(){enter(room.f,landingSpot)}
function pickStop(f){
 if(f===floorPick)key('e')
 else floorPick=f
}
function cabin(level){
 const n=Math.round(level)
 box(9,10,147,298,steel)
 box(13,14,139,290,'#121b28')
 for(const x of [22,28,134,140])box(x,15,2,278,steel)
 for(let y=16+Math.round(level*46)%46;y<257;y+=46){
  box(14,y,137,3,steel)
  rule(14,y,137,slate)
  for(const x of [22,28,134,140])box(x,y+1,2,2,sky)
 }
 for(let x=73;x<95;x+=6)box(x,14,2,57,sky)
 box(13,14,139,25,ink)
 center(82,23,'MERIDIAN   /   CAR 01',gold)
 // Open the two near walls of the one-tile car at double scale.
 ctx.drawImage(images.cab,33,41,100,216)
 for(let i=-2;i<=2;i++)box(67+Math.abs(i)*4,225+i*2,32-Math.abs(i)*8,2,'#532f37')
 ctx.drawImage(images.front1,33,41,100,216)
 box(13,258,139,46,ink);rule(13,258,139,slate)
 print(24,269,num(n),cream,3)
 const sign=Math.sign(floorPick-room.f)
 if(mode==='ride'){
  for(let i=0;i<6;i++)box(81-i,sign===1?274+i:285-i,2*i+1,1,red)
  right(143,276,'TO '+num(floorPick),gold)
 }else right(141,277,'AT LANDING',mint)
}
function liftDirectory(){
 const lead=floorOf(task()[0])
 for(let i=0;i<5;i++){
  const u=167+i*61
  center(u+28,49,['GENERAL','PERSONNEL','DATA','CONTROL','BOARD'][i],mint)
  for(let j=0;j<10;j++){
   const f=i*10+10-j,v=63+j*17
   const active=f===floorPick,open=access(f)
   box(u,v,57,15,active?gold:open?slate:steel)
   rule(u,v,57,active?cream:open?sky:slate)
   box(u+5,v+5,5,5,f===room.f?rust:state.seen.includes(f)?mint:ink)
   center(u+28,v+4,num(f),active?ink:open?cream:mint)
   if(!open||lead===f)right(u+52,v+4,lead===f?'*':'-',active?rust:lead===f?gold:red)
   rectHit(u,v,57,15,()=>pickStop(f))
  }
 }
 for(const [i,r] of world.ranks.entries()){
  const first=i?world.ranks[i-1].last/10:0,u=167+61*first
  const w=61*(r.last/10-first)-4,c='#'+r.color,active=rankAt(floorPick)===r
  box(u,236,w,17,active?c:steel)
  rule(u,236,w,c)
  center(u+(w>>1),241,['LINE','MIDDLE MANAGEMENT','SENIOR','EXECUTIVE'][i],active?ink:c)
 }
 print(167,265,rankAt(floorPick).title+'   /   '+rankAt(floorPick).person,mint)
 print(167,282,padActive?'↑ ↓  Floor     L R  Bank':'W S  Floor     A D  Bank',paper)
 right(467,282,'* Lead',gold)
}
function elevation(level){
 // Five scanlines per storey. Shaft 01 and its counterweight run in opposite
 // directions. The two service cars stay parked on the night shift.
 const lineAt=f=>296-Math.round((f-1)*5)
 const carY=lineAt(level),to=lineAt(floorPick)
 const brass='#bf996c',window='#3f536b'
 for(let y=51;y<=296;y+=25)rule(170,y,298,steel)
 box(202,47,219,253,slate)
 box(206,48,211,250,ink)
 for(let f=1;f<=50;f++){
  const y=lineAt(f)
  rule(203,y+2,217,f%10===1?sky:steel)
  const seen=state.seen.includes(f)
  for(let x=208;x<417;x+=8){
   if(x>=280&&x<344)continue
   box(x,y-1,6,3,f===floorPick?brass:seen?sky:window)
  }
  if(f%5===0||f===1){
   right(191,y-3,num(f),mint)
   rule(194,y,8,sky)
  }
  if(mode==='lift')rectHit(195,y-2,225,5,()=>pickStop(f))
 }
 for(const x of [204,239,273,348,382,417])box(x,47,2,253,sky)
 // Set-back winding house, roof parapet, aerial, podium and foundation.
 box(265,39,94,8,slate);box(270,40,83,7,steel)
 for(let x=272;x<353;x+=4)box(x,41,2,5,sky)
 box(366,34,1,13,mint);box(365,32,3,2,red)
 rule(201,46,221,mint);rule(201,47,221,sky)
 box(197,292,229,8,steel);rule(196,291,231,sky)
 for(let x=200;x<426;x+=8)box(x,293,5,6,brass)
 rule(184,300,255,mint);rule(176,303,271,slate)
 box(279,47,65,253,ink)
 for(const [i,y] of [carY,lineAt(40),lineAt(4)].entries()){
  const x=280+i*21
  box(x,48,1,252,brass);box(x+20,48,1,252,brass)
  box(x+7,44,8,5,brass);box(x+8,45,6,3,ink)
  box(x+7,48,1,y-48,mint);box(x+14,48,1,299-y,slate)
  box(x+13,345-y,3,5,sky)
  box(x+1,y-3,12,7,i?sky:gold)
  box(x+3,y-2,8,5,i?steel:rust)
  box(x+6,y-2,1,5,i?sky:gold)
 }
 rule(192,to,86,gold);rule(344,to,88,gold)
 box(431,to-6,36,13,access(floorPick)?gold:red)
 center(449,to-3,num(floorPick),ink)
 if(mode==='ride'){
  rule(281,carY,10,gold)
  rule(344,carY,76,red)
 }
}
function liftScreen(){
 cabin(room.f)
 print(167,16,num(floorPick)+'  '+floorName(floorPick),cream,2)
 if(elevationView)elevation(room.f)
 else liftDirectory()
 if(!access(floorPick)){
  const gate=nextGate()
  print(13,314,'Locked. Next clearance at '+floorCode(gate)+' / '+recordPlace(gate),gold)
 }else if(elevationView)print(13,314,'TOWER SECTION     /     01  Passenger      02  Express      03  Service',mint)
 else print(13,314,'Select a floor or inspect the shafts in elevation.',mint)
 button(13,335,floorPick===room.f?'E   Leave':'E   Go',gold,()=>key('e'))
 button(114,335,elevationView?'R   Panel':'R   Elevation',gold,()=>key('r'))
 button(284,335,'M   Book',mint,()=>key('m'));button(398,335,'ESC  Exit',mint,()=>key('escape'))
}
function ride(t){
 const p=Math.min(1,Math.max(0,(t-depart)/flight))
 const level=still?floorPick:room.f+(floorPick-room.f)*p*p*(3-2*p)
 cabin(level)
 print(167,16,num(floorPick)+'  '+floorName(floorPick),cream,2)
 elevation(level)
 print(13,315,'M.R.L.    /    RADIO       '+(muted||musicOff?'Speaker off':radio.car.name),mint)
 button(13,335,'E   Skip ride',gold,()=>key('e'))
 button(386,335,'J   Music',cream,()=>key('j'))
}
