// The illuminated rows follow the lift selection and discovered floors.
function directoryPanel(){
 const running=mode!=='title'&&mode!=='reset'&&room
 const f=running?(mode==='lift'?floorPick:room.f):0
 const accent=running?'#'+rankAt(f).color:gold
 box(0,0,640,360,'#112129')
 for(const x of [8,568]){
  box(x,12,64,336,steel);box(x,12,64,3,accent)
  box(x+4,19,56,325,ink)
 }
 center(40,28,'MERIDIAN',mint)
 center(40,44,f?num(f):'CC',accent,2)
 rule(19,67,42,slate)
 for(let i=1;i<=50;i++){
  const v=277-4*i
  const target=running&&i===floorOf(task()[0])
  const visited=running&&state.seen.includes(i)
  if(i===f)box(16,v-1,48,4,accent)
  for(let j=0;j<5;j++){
   const lit=running?visited&&j===0||has(i)&&j<4:(i*17+j*23)%11<3
   box(23+j*7,v,5,2,i===f?ink:target?gold:lit?mint:'#374d56')
  }
  if(i%10===0)box(17,v,3,1,i===f?ink:sky)
 }
 rule(19,285,42,slate)
 center(40,298,running?'FILED':'OCT 16',mint)
 center(40,317,running?num(state.found.length)+' / '+Object.keys(world.entries).length:'1958',cream)
 center(600,28,'CONTROL',mint)
 const confirm={title:saved?'Resume':'Start',intro:'Enter',note:'File',book:'Read',lift:'Go',
  decision:'Review',confirm:'Send',meeting:'Reply',reader:'Insert',code:'Enter',film:'Check',
  pause:'Resume',ending:'Return',ride:'Skip',reset:'Reset'}
 const keys=[['A',confirm[mode]||'Use']]
 if(!['title','ride'].includes(mode))keys.push(['B',mode==='play'?'Pause':'Back'])
 if(['play','book','reader','lift','code','meeting','decision','film'].includes(mode))keys.push(['X',mode==='book'?'Close':'Book'])
 if(mode==='title'&&saved)keys.push(['Y','New'])
 if(mode==='pause')keys.push(['Y','Title'])
 if(mode==='note'&&wire[page])keys.push(['Y','Replay'])
 if(['reader','book','lift','film'].includes(mode))keys.push(['L R',({book:'Tabs',lift:'Bank',film:'Film',reader:'Card'})[mode]])
 if(mode==='code')keys.push(['L','Erase'])
 if(mode==='title')keys.push(['+','Quit'])
 keys.push(['ZR','Zoom'],['ZL','Music'],['-','Sound'])
 keys.forEach(([key,label],i)=>{
  const v=48+i*35
  box(589,v,22,13,i===0?accent:slate)
  center(600,v+3,key,i===0?ink:cream)
  center(600,v+18,label,cream)
 })
 center(600,317,durable?'M.R.L.':'NO SAVE',durable?mint:red)
}
let zoomed=false,zoomX=80,zoomY=0,previousPanel=''
function present(){
 if(zoomed){
  output.drawImage(canvas,zoomX,zoomY,320,180,0,0,screen.width,screen.height)
  return
 }
 const signature=[mode,room?.id,floorPick,page,!!saved,state?.found.length,state?.seen.length,durable].join('/')
 if(previousPanel!==signature){
  previousPanel=signature
  ctx=panelContext
  directoryPanel()
  ctx=gameContext
 }
 panelContext.drawImage(canvas,80,4)
 output.drawImage(panel,0,0,screen.width,screen.height)
}
// Zoom never forwards its navigation or close button to an underlying choice.
function magnify(edge,axes,dir){
 if((edge&128)||(zoomed&&(edge&1))){
  zoomed=!zoomed;zoomX=80;zoomY=0
  present();return true
 }
 if(!zoomed)return false
 const moved=dirs[dir]||[0,0]
 function pan(i,v){return Math.abs(axes[i])>.25?Math.round(axes[i]*5):v*4}
 const x=Math.max(0,Math.min(160,zoomX+pan(2,moved[0])))
 const y=Math.max(0,Math.min(172,zoomY+pan(3,moved[1])))
 if(x!==zoomX||y!==zoomY){zoomX=x;zoomY=y;present()}
 return true
}
let nextFrame=0
function loop(now){
 pollPad(now)
 if(dirty&&(now>=flushAt||durable&&['pause','ending'].includes(mode))){
  const wasDurable=durable
  flushSave()
  if(wasDurable!==durable)draw()
 }
 if(now>=nextFrame){tick();nextFrame=now+31}
 requestAnimationFrame(loop)
}
async function start(){
 // Bound concurrent decodes on the console.
 const files=Object.keys(images)
 async function worker(){
  while(files.length){
   const name=files.pop(),img=new Image()
   await new Promise((resolve,reject)=>{
    img.onload=resolve;img.onerror=()=>reject(new Error('Cannot load '+name))
    img.src=images[name]
   })
   images[name]=img
  }
 }
 box(0,0,480,352,ink);center(240,166,'MERIDIAN    /    NIGHT SHIFT',cream,2)
 present()
 await Promise.all([worker(),worker(),worker(),worker()])
 ready=true;draw();requestAnimationFrame(loop)
}
start().catch(error=>{
 box(0,0,480,352,ink);center(240,145,'COULD NOT START',red,2)
 center(240,184,String(error).slice(0,65),paper)
 center(240,205,'+    Exit',gold)
 present()
 addEventListener('beforeunload',quitGame)
})
