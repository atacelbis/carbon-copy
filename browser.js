const aliases={ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d',Enter:'e',' ':'e',Backspace:'Backspace'}
document.addEventListener('keydown',e=>{
 const c=aliases[e.key]||e.key.toLowerCase()
 if(e.ctrlKey||e.metaKey||e.altKey||!(/^[wasdemnrqjotc0-9]$/.test(c)||['escape','Backspace'].includes(c)))return
 e.preventDefault()
 padActive=false
 if(e.repeat)return
 if(dirs[c])pressed.add(c)
 input(c)
})
document.addEventListener('keyup',e=>pressed.delete(aliases[e.key]||e.key.toLowerCase()))
window.addEventListener('blur',cancelInput)
// Keep the same input path for a touch, a mouse click and a keystroke.
const pad=[...document.querySelectorAll('#pad button')]
const [bookButton,useButton,backButton,soundButton]=document.querySelectorAll('#actions button')
const touchLayout=matchMedia('(any-pointer:coarse),(hover:none)')
let controlState=''
function updateControls(){
 const stateKey=[mode,muted,musicOff,!!saved,page].join('/')
 if(stateKey===controlState)return
 controlState=stateKey
 const angles=mode==='play'?[225,315,135,45]:[180,270,90,0]
 pad.forEach((b,i)=>b.style.setProperty('--angle',angles[i]+'deg'))
 function bind(b,k,label){b.dataset.k=k;b.textContent=label}
 const use={title:saved?'Resume':'Start',intro:'Enter',ride:'Skip',pause:'Resume',book:'Read',
  note:'Done',meeting:'Reply',lift:'Go',decision:'Select',confirm:'Send',reset:'Reset',ending:'Return'}
 bind(useButton,'e',use[mode]||'Use')
 bind(backButton,'escape',mode==='play'?'Pause':mode==='ending'?'Title':'Back')
 if(mode==='pause')bind(backButton,'n','Title')
 if(mode==='title'&&saved)bind(bookButton,'n','New')
 else if(mode==='note'&&wire[page])bind(bookButton,'r','Replay')
 else if(mode==='ops')bind(bookButton,'r','Ring')
 else if(['title','pause','ride','intro','note'].includes(mode))bind(bookButton,'j',musicOff?'Music +':'Music −')
 else bind(bookButton,'m',mode==='book'?'Close':'Book')
 bind(soundButton,'q',muted?'Unmute':'Mute')
}
for(const b of document.querySelectorAll('nav button')){
 const c=b.dataset.k
 if(!dirs[c]){b.onclick=()=>{padActive=false;input(b.dataset.k)};continue}
 b.onpointerdown=e=>{
  if(e.button!==0)return
  padActive=false;b.setPointerCapture(e.pointerId)
  pressed.add(c);input(c)
 }
 b.onlostpointercapture=b.onpointerup=b.onpointercancel=()=>pressed.delete(c)
 // Assistive technology can activate a button without a pointer event.
 b.onclick=e=>{if(e.detail===0)input(c)}
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)dropPad()})
function readController(now){
 if(!document.hidden)pollPad(now)
 requestAnimationFrame(readController)
}
requestAnimationFrame(readController)

canvas.addEventListener('wheel',e=>{
 if(mode==='book'||mode==='lift'){
  e.preventDefault()
  key((e.deltaY>0)===(mode==='book')?'s':'w')
 }
},{passive:false})
canvas.addEventListener('click',e=>{
 if(!ready)return
 padActive=false;audioOn()
 const r=canvas.getBoundingClientRect(),u=(e.clientX-r.left)*480/r.width,v=(e.clientY-r.top)*352/r.height
 for(const s of slots.slice().reverse())if(u>=s.x&&u<s.x+s.w&&v>=s.y&&v<s.y+s.h){s.fn();draw();return}
 if(mode!=='play')return
 if(v>303){input('e');return}
 for(const [i,j,k] of room.points){
  const [a,b]=xy(i,j)
  const wall=room.walls.some(([l,m])=>i===l&&j===m)
  if(Math.abs(u-a-(wall?(i?10:-10):0))<19&&v<=b+9&&v>=b-(wall?95:k==='exit'?8:51)){
   approach(i,j,true);return
  }
 }
 const [a,b]=xy(0,0),i=Math.round((u-a)/50+(v-b)/25),j=Math.round((v-b)/25-(u-a)/50)
 if(passable(i,j))approach(i,j,false)
 else if(room.objs.some(([l,m])=>l===i&&m===j))approach(i,j,true)
})
Promise.all(Object.keys(images).map(async n=>{
 const img=new Image();img.src='data:image/png;base64,'+images[n]
 await img.decode();images[n]=img
})).then(()=>{ready=true;draw();setInterval(tick,32)}).catch(err=>{
 print(15,144,'File damaged. Please extract a fresh copy.',cream);console.error(err)
})
