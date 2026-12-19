// Floor 22: the map view. You never steer Nick: he walks to whatever you chose,
// and everyone else walks their own timetable. Placeholder art, drawn in code.
(function(root){
const M=root.F22MAPS
const TW=16,TH=8 // half a tile, in pixels
const LABEL={keypunch:'KEYPUNCH',machine:'IBM 704',typing:'TYPING POOL',recep21:'RECEPTION',pantry:'PANTRY',office:'YOUR OFFICE',outer:'OUTER OFFICE',bullpen:'DRAFTING ROOM',art:'MODEL SHOP',pruitt:'MR PRUITT',recep22:'RECEPTION',hensley:'MR HENSLEY',conf:'CONFERENCE',hall6:'HALL',apt:'6C'}
const P=(x,y)=>[(x-y)*TW,(x+y)*TH]

// --- walking -----------------------------------------------------------
function grid(map){
 if(map._grid)return map._grid
 const room={},block=new Set()
 for(const id in map.rooms){const r=map.rooms[id];for(let x=r.x;x<r.x+r.w;x++)for(let y=r.y;y<r.y+r.h;y++)room[x+','+y]=id}
 for(const f of map.furniture)for(let x=f.x;x<f.x+f.w;x++)for(let y=f.y;y<f.y+f.h;y++)block.add(x+','+y)
 const door={}
 for(const [a,b] of map.doors){const ka=a.join(','),kb=b.join(',');(door[ka]=door[ka]||[]).push(b);(door[kb]=door[kb]||[]).push(a)}
 return map._grid={room,block,door}
}
function near(map,c){
 const g=grid(map),k=c.join(','),out=[]
 for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
  const n=[c[0]+dx,c[1]+dy],kn=n.join(',')
  if(g.room[kn]&&g.room[kn]===g.room[k]&&!g.block.has(kn))out.push(n)
 }
 for(const n of g.door[k]||[])if(!g.block.has(n.join(',')))out.push(n)
 return out
}
function path(map,a,b){
 a=[Math.round(a[0]),Math.round(a[1])]
 const key=c=>c.join(','),seen={[key(a)]:null},q=[a]
 while(q.length){
  const c=q.shift()
  if(c[0]===b[0]&&c[1]===b[1]){const out=[];let k=key(c);while(seen[k]!==null){out.unshift(k.split(',').map(Number));k=seen[k]};return out}
  for(const n of near(map,c)){const kn=key(n);if(!(kn in seen)){seen[kn]=key(c);q.push(n)}}
 }
 return [b]
}
function mapFor(G){
 if(G.place==='lift_las'){const f=G.liftAt.lift_las;return f==='20'?'f20':f==='21'?'f21':f==='22'?'f22':null}
 return M.PLACE_MAP[G.place]||null
}
// Where everyone should be on this map right now.
function targets(G,mapId){
 const map=M.MAPS[mapId],g=grid(map),out={},used=new Set()
 const take=c=>{used.add(c.join(','));return c}
 const free=c=>c&&!used.has(c.join(','))&&!g.block.has(c.join(','))
 const roomOf=id=>map.rooms[id]?id:null
 // Nick first.
 let you=null
 if(G.place==='lift_las')you=map.lift
 else if(roomOf(G.place)){
  const sp=map.spots[G.place]
  if(G.talk&&G.npcs[G.talk.id].loc===G.place){you=null}else you=sp.you
 }
 // Then the people in the rooms on this map.
 const ids=Object.keys(G.npcs).filter(id=>roomOf(G.npcs[id].loc))
 for(const id of ids){
  const loc=G.npcs[id].loc,sp=map.spots[loc]
  let c=sp[id]&&free(sp[id])?sp[id]:(sp.gather||[]).find(free)
  if(!c){const r=map.rooms[loc];for(let x=r.x;x<r.x+r.w&&!c;x++)for(let y=r.y;y<r.y+r.h&&!c;y++)if(free([x,y])&&!(you&&you[0]===x&&you[1]===y))c=[x,y]}
  if(c)out[id]=take(c)
 }
 if(G.place==='lift_las'&&G.npcs.lou.loc==='lift_las')out.lou=[map.lift[0]+.35,map.lift[1]-.1]
 // Talking: stand next to them.
 if(G.talk&&out[G.talk.id]){
  const t=out[G.talk.id],opts=near(map,t.map(Math.round)).filter(c=>!used.has(c.join(',')))
  you=opts.sort((a,b)=>(b[0]+b[1])-(a[0]+a[1]))[0]||sp0(map,G.place)
 }
 if(you)out.you=you
 return out
}
const sp0=(map,pl)=>map.spots[pl]?map.spots[pl].you:map.lift

// --- drawing -----------------------------------------------------------
function shade(hex,f){const n=parseInt(hex.slice(1),16);let r=n>>16,g=n>>8&255,b=n&255;r=Math.max(0,Math.min(255,r*f|0));g=Math.max(0,Math.min(255,g*f|0));b=Math.max(0,Math.min(255,b*f|0));return '#'+((r<<16)|(g<<8)|b).toString(16).padStart(6,'0')}
function poly(c,pts,fill){c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(const p of pts.slice(1))c.lineTo(p[0],p[1]);c.closePath();c.fillStyle=fill;c.fill()}
function floorTile(c,x,y,col){const [a,b]=P(x,y),[r1,r2]=P(x+1,y),[d1,d2]=P(x+1,y+1),[l1,l2]=P(x,y+1);poly(c,[[a,b],[r1,r2],[d1,d2],[l1,l2]],col)}
function box(c,f){
 const z=f.ht,[ax,ay]=P(f.x,f.y),[bx,by]=P(f.x+f.w,f.y),[cx,cy]=P(f.x+f.w,f.y+f.h),[dx,dy]=P(f.x,f.y+f.h)
 poly(c,[[dx,dy-z],[cx,cy-z],[cx,cy],[dx,dy]],shade(f.side,.85))
 poly(c,[[cx,cy-z],[bx,by-z],[bx,by],[cx,cy]],f.side)
 poly(c,[[ax,ay-z],[bx,by-z],[cx,cy-z],[dx,dy-z]],f.top)
 const [mx,my]=P(f.x+f.w/2,f.y+f.h/2),t=my-z
 if(f.thing==='typewriter'){c.fillStyle='#2a2620';c.fillRect(mx-3,t-3,6,3);c.fillStyle='#e9e0c9';c.fillRect(mx-2,t-5,4,2)}
 if(f.thing==='plant'){c.fillStyle='#5f6b3a';for(const [ox,oy] of [[-3,-6],[3,-7],[0,-10],[-1,-4],[2,-3]])c.fillRect(mx+ox-1,t+oy,3,5);c.fillStyle='#b8603f';c.fillRect(mx-3,t+1,6,4)}
 if(f.thing==='board'){c.fillStyle='#2f6b6b';c.fillRect(mx-4,t-1,8,3)}
 if(f.thing==='cooler'){c.fillStyle='#8fc0d0';c.fillRect(mx-3,t-6,6,6)}
 if(f.thing==='switchboard'){c.fillStyle='#c9962d';for(let i=0;i<4;i++)c.fillRect(mx-6+i*4,t-2,2,2)}
 if(f.thing==='radio'){c.fillStyle='#c9962d';c.fillRect(mx-3,t-4,6,4)}
 if(f.thing==='barcart'){c.fillStyle='#e9e0c9';c.fillRect(mx-3,t-5,2,5);c.fillRect(mx+1,t-6,2,6)}
 if(f.thing==='keypunch'){c.fillStyle='#e9e0c9';c.fillRect(mx-4,t-2,8,2);c.fillStyle='#2a2620';c.fillRect(mx-2,t-4,4,1)}
 if(f.thing==='cards'){c.fillStyle='#f1e9d8';for(let i=0;i<3;i++)c.fillRect(mx-6+i*5,t-2,4,2)}
 if(f.thing==='frame'){const [lx,ly]=P(f.x,f.y+f.h);for(let i=0;i<4;i++){c.fillStyle=(i+Math.floor(performance.now()/300))%3?'#c9962d':'#e8e0a0';c.fillRect(lx+4+i*4,ly-z+6,2,2)}}
 if(f.thing==='tape'){const [lx,ly]=P(f.x,f.y+f.h),a=performance.now()/180*(f.x%3?1:-1);for(const oy of [5,11]){c.fillStyle='#2a2620';c.beginPath();c.arc(lx+8,ly-z+oy,3.4,0,7);c.fill();c.fillStyle='#e9e0c9';c.fillRect(lx+8+Math.round(Math.cos(a)*2)-1,ly-z+oy+Math.round(Math.sin(a)*2)-1,2,2)}}
 if(f.thing==='console'){for(let i=0;i<10;i++){c.fillStyle=(i*7+Math.floor(performance.now()/120))%5?'#5a3a26':'#ffd76a';c.fillRect(mx-10+i*2,t-2,1,1)}}
 if(f.thing==='printer'){c.fillStyle='#f1e9d8';c.fillRect(mx-3,t-4,6,4)}
 if(f.thing==='ship'){c.fillStyle='#efe6d2';c.fillRect(mx-1,t-9,2,8);c.fillStyle='#6e4527';c.fillRect(mx-4,t-2,8,2)}
}
function wallSeg(c,a,b,h,col,glass){
 const pts=[[a[0],a[1]-h],[b[0],b[1]-h],[b[0],b[1]],[a[0],a[1]]]
 if(glass){
  poly(c,[[a[0],a[1]-7],[b[0],b[1]-7],[b[0],b[1]],[a[0],a[1]]],col)
  c.globalAlpha=.28;poly(c,[[a[0],a[1]-h],[b[0],b[1]-h],[b[0],b[1]-7],[a[0],a[1]-7]],'#bfe0e0');c.globalAlpha=1
  c.strokeStyle='#8a5a34';c.lineWidth=1;c.beginPath();c.moveTo(a[0],a[1]-h);c.lineTo(b[0],b[1]-h);c.stroke()
 }else{poly(c,pts,col);c.fillStyle='rgba(0,0,0,.06)';c.fillRect(Math.min(a[0],b[0]),Math.min(a[1],b[1])-3,Math.abs(b[0]-a[0])||1,3)}
}
function figure(c,x,y,look,step,face,name,hl){
 const [px,py]=P(x+.5,y+.5)
 c.fillStyle='rgba(40,25,10,.22)';c.beginPath();c.ellipse(px,py,5,2.5,0,0,7);c.fill()
 const bob=step?Math.abs(Math.sin(step))*1:0,lx=step?Math.round(Math.sin(step)*1.5):0
 c.fillStyle=look.dress?shade(look.suit,.8):'#2a2620'
 c.fillRect(px-3+lx,py-5,2,5);c.fillRect(px+1-lx,py-5,2,5)
 c.fillStyle=look.suit;c.fillRect(px-4,py-14-bob,8,look.dress?11:10)
 if(look.dress){c.fillRect(px-5,py-6-bob,10,3)}
 c.fillStyle=look.turtleneck?look.suit:'#f1e9d8';c.fillRect(px-1,py-14-bob,2,3)
 if(look.tie){c.fillStyle=look.tie;c.fillRect(px-.5,py-12-bob,1,4)}
 c.fillStyle=look.skin;c.fillRect(px-3,py-20-bob,6,6)
 c.fillStyle=look.hair
 if(look.style==='bald'){c.fillRect(px-3,py-18-bob,1,3);c.fillRect(px+2,py-18-bob,1,3)}
 else if(look.style==='cap'){c.fillStyle=look.suit;c.fillRect(px-4,py-22-bob,8,3);c.fillStyle='#c9962d';c.fillRect(px-4,py-20-bob,8,1)}
 else if(look.style==='bun'){c.fillRect(px-3,py-21-bob,6,2);c.fillRect(px-2,py-23-bob,4,2)}
 else if(look.style==='curly'||look.style==='bob'){c.fillRect(px-4,py-21-bob,8,3);c.fillRect(px-4,py-18-bob,1,4);c.fillRect(px+3,py-18-bob,1,4)}
 else c.fillRect(px-3,py-21-bob,6,2)
 if(face){c.fillStyle='#2a2620';if(face==='s'){c.fillRect(px-2,py-17-bob,1,1);c.fillRect(px+1,py-17-bob,1,1)}else c.fillRect(px+(face==='e'?1:-2),py-17-bob,1,1)}
 if(name){c.font='7px sans-serif';c.textAlign='center';const w=c.measureText(name).width+4
  c.fillStyle=hl?'rgba(169,90,46,.92)':'rgba(42,38,32,.65)';c.fillRect(px-w/2,py-32-bob,w,9);c.fillStyle='#f1e9d8';c.fillText(name,px,py-25-bob)}
}

// --- the view ----------------------------------------------------------
function create(canvas){
 const c=canvas.getContext('2d')
 const S={mapId:null,actors:{},card:null,waiters:[],G:null,t:0,last:0,hover:null}
 function sizeFor(map){const w=(map.W+map.H)*TW+48,h=(map.W+map.H)*TH+70;canvas.width=w;canvas.height=h;S.ox=map.H*TW+24;S.oy=46}
 function cell(a){return [Math.round(a.x),Math.round(a.y)]}
 function walkTo(id,to,speed){
  const a=S.actors[id],map=M.MAPS[S.mapId]
  const p=path(map,cell(a),to.map(Math.round))
  if(p.length&&(Math.abs(to[0]-Math.round(to[0]))>0||Math.abs(to[1]-Math.round(to[1]))>0))p[p.length-1]=to
  a.path=p.length?p:[to];a.speed=speed
 }
 function done(){return !Object.values(S.actors).some(a=>a.path&&a.path.length&&a.id==='you')}
 function wait(){return new Promise(r=>{if(done())r();else S.waiters.push(r)})}
 // Bring the picture in line with the game. Returns when Nick has arrived.
 async function show(G,opts={}){
  S.G=G
  const id=mapFor(G)
  if(!id){
   if(S.mapId&&S.actors.you&&opts.animate!==false){walkTo('you',M.MAPS[S.mapId].lift,7);await wait()}
   S.mapId=null;S.actors={};S.card=G.place;return
  }
  const map=M.MAPS[id],T=targets(G,id)
  if(id!==S.mapId){
   if(S.mapId&&S.actors.you&&opts.animate!==false){walkTo('you',M.MAPS[S.mapId].lift,7);await wait()}
   const fresh=S.mapId===null&&opts.animate===false
   S.mapId=id;S.card=null;sizeFor(map);S.actors={}
   for(const k in T)if(k!=='you')S.actors[k]={id:k,x:T[k][0],y:T[k][1],path:[]}
   if(T.you){
    const start=fresh?T.you:map.lift
    S.actors.you={id:'you',x:start[0],y:start[1],path:[]}
    if(!fresh)walkTo('you',T.you,7)
   }
   return wait()
  }
  // Whoever you're about to talk to is already standing where they should be.
  if(G.talk&&S.actors[G.talk.id]&&T[G.talk.id]){const a=S.actors[G.talk.id];a.x=T[G.talk.id][0];a.y=T[G.talk.id][1];a.path=[]}
  for(const k in T){
   if(!S.actors[k]){S.actors[k]={id:k,x:map.lift[0],y:map.lift[1],path:[]};if(opts.animate===false){S.actors[k].x=T[k][0];S.actors[k].y=T[k][1]}}
   const a=S.actors[k],tgt=T[k]
   if(Math.abs(a.x-tgt[0])>.01||Math.abs(a.y-tgt[1])>.01){
    const last=a.path&&a.path[a.path.length-1]
    if(!last||last[0]!==tgt[0]||last[1]!==tgt[1])walkTo(k,tgt,k==='you'?7:6)
   }
  }
  for(const k in S.actors)if(!T[k]&&!S.actors[k].leaving){S.actors[k].leaving=true;walkTo(k,map.lift,6)}
  if(opts.animate===false)for(const k in S.actors){const a=S.actors[k];if(a.path&&a.path.length){const l=a.path[a.path.length-1];a.x=l[0];a.y=l[1];a.path=[]}if(a.leaving)delete S.actors[k]}
  return wait()
 }
 function skip(){for(const k in S.actors){const a=S.actors[k];if(a.path&&a.path.length){const l=a.path[a.path.length-1];a.x=l[0];a.y=l[1];a.path=[]}if(a.leaving)delete S.actors[k]};flush()}
 function flush(){if(done()){const w=S.waiters;S.waiters=[];w.forEach(f=>f())}}
 function step(dt){
  for(const k in S.actors){
   const a=S.actors[k]
   if(!a.path||!a.path.length){a.walking=0;continue}
   const [tx,ty]=a.path[0],dx=tx-a.x,dy=ty-a.y,d=Math.hypot(dx,dy),mv=a.speed*dt
   a.face=Math.abs(dx)>Math.abs(dy)?(dx>0?'e':'w'):(dy>0?'s':'n')
   if(d<=mv){a.x=tx;a.y=ty;a.path.shift();if(!a.path.length&&a.leaving)delete S.actors[k]}
   else{a.x+=dx/d*mv;a.y+=dy/d*mv}
   a.walking=(a.walking||0)+dt*14
  }
  flush()
 }
 function drawCard(){
  canvas.width=584;canvas.height=300
  const G=S.G,pl=root.F22WORLD.PLACES[S.card]
  const tones={street:['#c9b78f','#8a6a48'],midtown:['#5a3a26','#2a1c12'],lassiter:['#ddd6c6','#b9ad8c'],ardmore:['#cdbb96','#8a6a48']}
  const [a,b]=tones[pl.area]||tones.lassiter,gr=c.createLinearGradient(0,0,0,300)
  gr.addColorStop(0,a);gr.addColorStop(1,b);c.fillStyle=gr;c.fillRect(0,0,584,300)
  // A few buildings or a bar back, as a stage flat.
  if(pl.area==='street'){for(let i=0;i<9;i++){const h=90+((i*53)%110);c.fillStyle=shade('#6d6457',.8+i%3*.1);c.fillRect(i*66,300-h-40,60,h);c.fillStyle='#f1d98a';for(let y=300-h-30;y<260;y+=14)for(let x=i*66+6;x<i*66+56;x+=12)if((x*y)%7<4)c.fillRect(x,y,5,6)}c.fillStyle='#4a4038';c.fillRect(0,260,584,40)}
  if(pl.area==='midtown'){c.fillStyle='#9a5a2e';c.fillRect(0,190,584,24);c.fillStyle='#c9a050';for(let x=30;x<560;x+=46)c.fillRect(x,120,10,60);c.fillStyle='rgba(241,217,138,.25)';c.fillRect(0,80,584,100)}
  if(pl.area==='lassiter'||pl.area==='ardmore'){c.fillStyle='rgba(255,255,255,.18)';for(let x=0;x<584;x+=60)c.fillRect(x,0,2,300);c.fillStyle=shade(b,.8);c.fillRect(250,90,84,150);c.fillStyle='#c9962d';c.fillRect(254,94,76,4)}
  c.fillStyle='rgba(42,38,32,.82)';c.fillRect(0,236,584,64)
  c.fillStyle='#f1e9d8';c.font='bold 18px "Courier New",monospace';c.textAlign='left';c.fillText(pl.name,22,266)
  c.font='12px "Courier New",monospace';c.fillStyle='#d8cdb6';c.fillText('No map here yet. The choices below still work.',22,286)
  tint(G,584,300)
 }
 function tint(G,w,h){
  if(!G)return
  const t=G.t%1440
  const [col,al]=t<540?['#ffe2b0',.12]:t<1020?[null,0]:t<1200?['#e0904a',.2]:['#1c2a48',.45]
  if(!col)return
  c.save();c.globalCompositeOperation='multiply';c.globalAlpha=al;c.fillStyle=col;c.fillRect(0,0,w,h);c.restore()
 }
 function draw(){
  c.imageSmoothingEnabled=false
  if(!S.mapId){if(S.card)drawCard();return}
  const map=M.MAPS[S.mapId],g=grid(map),G=S.G
  c.fillStyle='#d9cfbb';c.fillRect(0,0,canvas.width,canvas.height)
  c.save();c.translate(S.ox,S.oy)
  for(const id in map.rooms){const r=map.rooms[id];for(let x=r.x;x<r.x+r.w;x++)for(let y=r.y;y<r.y+r.h;y++)floorTile(c,x,y,r.floor[(x+y)&1])}
  // Highlight where you are.
  if(G&&map.rooms[G.place]){const r=map.rooms[G.place];c.globalAlpha=.10;for(let x=r.x;x<r.x+r.w;x++)for(let y=r.y;y<r.y+r.h;y++)floorTile(c,x,y,'#fff6d8');c.globalAlpha=1}
  // Room names, painted on the floor.
  c.font='bold 7px sans-serif';c.textAlign='center'
  for(const id in map.rooms){const r=map.rooms[id],[lx,ly]=P(r.x+r.w/2,r.y+r.h-.6);c.fillStyle=id===(G&&G.place)?'rgba(154,90,46,.9)':id==='office'||id==='apt'?'rgba(47,107,107,.9)':'rgba(42,38,32,.38)';c.fillText(LABEL[id]||id,lx,ly)}
  const items=[]
  const doorAt=(a,b)=>map.doors.some(([p,q])=>(p[0]===a[0]&&p[1]===a[1]&&q[0]===b[0]&&q[1]===b[1])||(q[0]===a[0]&&q[1]===a[1]&&p[0]===b[0]&&p[1]===b[1]))
  for(const id in map.rooms){
   const r=map.rooms[id]
   for(let x=r.x;x<r.x+r.w;x++){
    if(doorAt([x,r.y],[x,r.y-1]))continue
    const outer=r.y===0,h=outer?30:22,lift=outer&&map.lift[0]===x&&map.lift[1]===r.y
    items.push({d:x+r.y-.6,f:()=>{wallSeg(c,P(x,r.y),P(x+1,r.y),h,r.wall,!outer);if(lift){const [ax,ay]=P(x,r.y),[bx,by]=P(x+1,r.y);poly(c,[[ax+2,ay-22],[bx-2,by-22],[bx-2,by-1],[ax+2,ay-1]],'#b0a080');c.fillStyle='#c9962d';c.fillRect((ax+bx)/2-3,Math.min(ay,by)-28,6,3)}}})
   }
   for(let y=r.y;y<r.y+r.h;y++){
    if(doorAt([r.x,y],[r.x-1,y]))continue
    const outer=r.x===0,h=outer?30:22
    items.push({d:r.x+y-.6,f:()=>wallSeg(c,P(r.x,y),P(r.x,y+1),h,shade(r.wall,.92),!outer)})
   }
  }
  for(const f of map.furniture)items.push({d:f.x+f.y+(f.w+f.h)/2-.5,f:()=>box(c,f)})
  const office=G&&G.weekday<5&&G.t>=540&&G.t<1035
  if(office)for(const [x,y,col] of map.extras||[])items.push({d:x+y+.9,f:()=>figure(c,x+.1,y+.75,{suit:col,skin:'#e0b090',hair:'#3a2a1e',style:'bob',dress:true},0,null)})
  const talking=G&&G.talk&&G.talk.id
  for(const k in S.actors){
   const a=S.actors[k],look=M.LOOKS[k]||M.LOOKS.you
   const name=k==='you'?'You':root.F22NPCS.NPCS[k].short
   items.push({d:a.x+a.y+1,f:()=>figure(c,a.x,a.y,look,a.walking,a.face||'s',name,k===talking||k==='you')})
  }
  items.sort((p,q)=>p.d-q.d).forEach(i=>i.f())
  c.restore()
  tint(G,canvas.width,canvas.height)
  c.fillStyle='rgba(42,38,32,.75)';c.font='bold 11px "Courier New",monospace';c.textAlign='left';c.fillText(map.name.toUpperCase(),10,16)
 }
 function loop(now){
  const dt=Math.min(.05,(now-(S.last||now))/1000);S.last=now
  step(dt);draw();requestAnimationFrame(loop)
 }
 requestAnimationFrame(loop)
 return {show,skip,busy:()=>!done(),state:S}
}

// --- portraits ---------------------------------------------------------
// A 24x24 head and shoulders, scaled up. The face follows the mood they show.
function portrait(canvas,id,mood){
 const c=canvas.getContext('2d'),L=M.LOOKS[id]||M.LOOKS.you,s=canvas.width/24
 c.imageSmoothingEnabled=false
 const px=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x*s,y*s,w*s,h*s)}
 const bg={elated:'#e9c97a',happy:'#e3d39b',content:'#d8cdb6',bored:'#cbc6b8',tired:'#bfb8a8',exhausted:'#aaa294',irritable:'#d9a77f',angry:'#c97a5f',sad:'#a8b3b8'}[mood]||'#d8cdb6'
 px(0,0,24,24,bg)
 px(3,18,18,6,L.suit)
 if(L.turtleneck)px(9,16,6,4,L.suit);else{px(10,17,4,3,'#f1e9d8');if(L.tie)px(11,18,2,6,L.tie)}
 if(L.dress)px(9,17,6,2,shade(L.suit,1.15))
 px(10,15,4,3,shade(L.skin,.92))
 px(7,5,10,11,L.skin)
 px(6,9,1,3,shade(L.skin,.9));px(17,9,1,3,shade(L.skin,.9))
 const h=L.hair
 if(L.style==='bald'){px(6,7,2,4,h);px(16,7,2,4,h)}
 else if(L.style==='cap'){px(6,3,12,3,L.suit);px(5,6,14,1,'#2a2620');px(6,5,12,1,'#c9962d')}
 else if(L.style==='bun'){px(7,4,10,3,h);px(9,1,6,3,h);px(6,6,1,4,h);px(17,6,1,4,h)}
 else if(L.style==='curly'){px(6,3,12,4,h);px(5,5,2,9,h);px(17,5,2,9,h);px(8,2,8,1,h)}
 else if(L.style==='bob'){px(6,4,12,3,h);px(5,6,2,9,h);px(17,6,2,9,h)}
 else if(L.style==='slick'){px(7,4,10,2,h);px(6,5,2,3,h)}
 else if(L.style==='messy'){px(7,3,10,3,h);px(6,4,2,3,h);px(14,2,3,2,h)}
 else{px(7,4,10,2,h);px(6,5,1,3,h);px(17,5,1,3,h)}
 const ink='#2a2620'
 // Eyes and brows
 const lid=mood==='tired'||mood==='exhausted'||mood==='bored'
 px(9,10,2,lid?1:2,ink);px(13,10,2,lid?1:2,ink)
 if(L.glasses){c.strokeStyle=ink;c.lineWidth=s*.6;c.strokeRect(8.4*s,9.4*s,3.2*s,3*s);c.strokeRect(12.4*s,9.4*s,3.2*s,3*s)}
 if(mood==='angry'||mood==='irritable'){px(8,8,3,1,ink);px(13,8,3,1,ink);px(10,7,1,1,ink);px(13,7,1,1,ink)}
 else if(mood==='sad'){px(9,8,2,1,ink);px(13,8,2,1,ink);px(8,9,1,1,ink);px(15,9,1,1,ink)}
 else{const bc=h==='#d8d4cc'||h==='#cfcac2'?'#8a8070':h;px(9,8,2,1,bc);px(13,8,2,1,bc)}
 // Mouth
 const m='#8a3a2a'
 if(mood==='elated'){px(9,13,6,1,m);px(10,14,4,1,'#f1e9d8')}
 else if(mood==='happy'){px(10,13,4,1,m);px(9,12,1,1,m);px(14,12,1,1,m)}
 else if(mood==='angry'){px(10,13,4,1,m);px(9,14,1,1,m);px(14,14,1,1,m)}
 else if(mood==='sad'||mood==='exhausted'){px(10,13,4,1,m);px(9,14,1,1,m);px(14,14,1,1,m)}
 else if(mood==='bored'||mood==='tired'){px(10,13,3,1,m)}
 else px(10,13,4,1,m)
 if(mood==='exhausted'||mood==='tired'){px(9,12,2,1,shade(L.skin,.85));px(13,12,2,1,shade(L.skin,.85))}
}

const V={create,portrait,path,targets,grid,mapFor}
if(typeof module!=='undefined')module.exports=V
root.F22View=V
})(typeof window!=='undefined'?window:globalThis)
