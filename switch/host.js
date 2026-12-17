// nx.js has no DOM. Keep the original 480x352 surface and scale only the
// finished picture, leaving room for the two instruments on a 16:9 display.
const nativeSwitch=true,still=false
const surface=(w,h)=>new OffscreenCanvas(w,h)
const canvas=surface(480,352),panel=surface(640,360)
const output=screen.getContext('2d')
const gameContext=canvas.getContext('2d'),panelContext=panel.getContext('2d')
let ctx=gameContext
for(const c of [gameContext,panelContext,output])c.imageSmoothingEnabled=false
const announce=()=>{}

// Alternate two small snapshots. A power loss during a write still leaves
// the previous notebook, and walking does not write to SD on every step.
const directory='sdmc:/switch/carbon-copy/'
let sequence=0,cache={},dirty=false,flushAt=0
for(const i of [0,1]){
 try{
  const bytes=Switch.readFileSync(directory+'night-'+i+'.json')
  if(!bytes)continue
  const data=JSON.parse(new TextDecoder().decode(bytes))
  if(data.sequence>sequence&&data.values){
   cache=data.values;sequence=data.sequence
  }
 }catch{} // A missing or interrupted snapshot is safe to skip.
}
function flushSave(){
 if(!dirty)return
 try{
  Switch.mkdirSync(directory)
  const next=sequence+1
  Switch.writeFileSync(directory+'night-'+(next%2)+'.json',JSON.stringify({sequence:next,values:cache}))
  sequence=next;dirty=false;durable=true
 }catch{
  durable=false;flushAt=performance.now()+3000
 }
}
const saveStore={
 getItem:k=>cache[k]??null,
 setItem(k,v){
  if(cache[k]===v)return
  cache[k]=v
  if(!dirty)flushAt=performance.now()+1000
  dirty=true
 }
}
function quitGame(){flushSave();Switch.exit()}
addEventListener('beforeunload',e=>e.preventDefault())
addEventListener('unload',flushSave)
