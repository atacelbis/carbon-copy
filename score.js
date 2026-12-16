// A quiet electric piano, bass and vibraphone. Music only in the car.
let ac=null,bus,voice=null,beat=0,nextBeat=0
function audioOn(){
 if(muted||!window.AudioContext)return
 if(!ac){
  ac=new AudioContext()
  bus=ac.createGain();bus.gain.value=.52;bus.connect(ac.destination)
 }
 if(ac.state==='suspended')ac.resume()
}
function tone(f,h=.1,v=.08,type='sine',at=0){
 if(!ac||muted)return
 const t=ac.currentTime+at,o=ac.createOscillator(),g=ac.createGain()
 o.type=type;o.frequency.value=f
 g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.01)
 g.gain.exponentialRampToValueAtTime(.0001,t+h+.01)
 o.connect(g);g.connect(bus);o.start(t);o.stop(t+h+.03)
}
function chime(){tone(784,.94,.14);tone(659,.9,.12,'sine',.16)}
const chords=[[41,57,60,64],[38,53,60,64],[43,58,62,65],[36,58,62,64],[45,55,60,64],[38,54,60,65],[43,53,58,62],[36,52,58,62]]
const tune=[72,0,69,67,0,65,0,64, 65,0,69,72,0,0,0,0, 74,0,70,69,67,0,0,0, 64,0,67,69,0,0,67,0,
 72,0,76,74,0,72,0,69, 66,0,69,72,0,0,70,0, 69,0,67,65,0,62,0,0, 64,0,62,0,60,0,0,0]
function music(){
 if(!ac||muted||!['lift','ride'].includes(mode)||ac.currentTime<nextBeat)return
 const pitch=n=>440*Math.pow(2,(n-69)/12),ch=chords[beat>>3],p=beat%8
 if(p===0||p===4)tone(pitch(ch[0]+(p?7:0)),.74,.15,'triangle')
 if([0,3,6].includes(p))ch.slice(1).forEach((n,i)=>tone(pitch(n),.88,.066,'sine',i*.016))
 if(tune[beat]){
  tone(pitch(tune[beat]),.69,.10)
  tone(pitch(tune[beat]+12),.29,.018)
 }
 beat=(beat+1)%64;nextBeat=ac.currentTime+.251
}
function hush(){if(voice){voice.pause();voice=null}}
function speak(id){
 hush()
 if(muted||!wire[id])return
 tone(830,.14);tone(455,.13,.05,'sine',.12)
 voice=new Audio('data:audio/mpeg;base64,'+wire[id]);voice.onended=draw;voice.onplaying=draw;voice.play().catch(()=>{})
}
function toggleSound(){
 muted=!muted;store('cc-silent',muted)
 if(muted){hush();if(ac)ac.suspend()}else{audioOn();tone(660);if(mode==='note')speak(page)}
 draw()
}

// The single unclaimed extension in each phone room rings twice, then waits.
let lastRing=-1
function ambience(){
 if(!ac||muted||![112,119,139].includes(room.id)||has(room.index))return
 const dt=performance.now()-changed
 const interval=changed+Math.floor(dt/6100)*6100
 if(lastRing===interval||dt%6100>100)return
 lastRing=interval
 for(const f of [932,1201])for(const delay of [0,.50]){
  for(let i=0;i<6;i++)tone(f,.097,.034,'sine',delay+i*.055)
 }
}
