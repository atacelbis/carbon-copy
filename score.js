let ac=null,bus,voice=null,beat=0,nextBeat=0
let musicOff=!!read('cc-radio-off'),program='',channel=null,bank=null
function audioOn(){
 if(muted||!globalThis.AudioContext)return
 if(!ac){
  ac=new AudioContext()
  bus=ac.createGain();bus.gain.value=.52;bus.connect(ac.destination)
  bank=makeBank(ac)
 }
 if(ac.state==='suspended'||ac.state==='interrupted')ac.resume()
}
function tone(f,h=.1,v=.08,type='sine',at=0){
 if(!ac||muted)return
 const t=ac.currentTime+at,g=ac.createGain()
 const o=nativeSwitch?ac.createBufferSource():ac.createOscillator()
 if(nativeSwitch){
  o.buffer=bank[type]||bank.keys;o.loop=true;o.playbackRate.value=f*64/ac.sampleRate
 }else{o.type=type;o.frequency.value=f}
 g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.01)
 g.gain.exponentialRampToValueAtTime(.0001,t+h+.01)
 o.connect(g);g.connect(bus);o.start(t);o.stop(t+h+.03)
}
function chime(){tone(784,.94,.14);tone(659,.9,.12,'sine',.16)}
function hush(){if(voice){voice.pause();voice=null}}
function speak(id){
 hush()
 if(muted||!wire[id])return
 tone(830,.14);tone(455,.13,.05,'sine',.12)
 const track=voice=new Audio(nativeSwitch?wire[id]:'data:audio/mpeg;base64,'+wire[id])
 track.onended=draw
 const play=()=>{if(voice===track)track.play().catch(()=>{})}
 if(nativeSwitch)track.oncanplaythrough=play
 else play()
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

// Meridian's in-house radio. Each bar has a root, three upper voices and
// eight melody slots. A dash sustains the last syllable, a dot rests.
const harmony={
 // Night entrance. Hold D under the first four changes, then let the
 // inner voices move in semitones before the lift bell returns.
 D9m:[38,53,57,64],EsD:[38,55,58,63],D6m:[38,53,59,62],Dflat9:[38,52,57,63],
 Bmaj:[34,53,57,62],G9m:[31,53,58,62],Asus:[33,52,55,62],Aflat9:[33,55,58,61],
 F6:[41,53,57,62],Fs7:[42,52,57,60],G6m:[43,52,58,62],Ab5:[33,52,55,63],
 F:[41,57,60,64],Dm:[38,53,60,64],Gm:[43,58,62,65],C7:[36,58,62,64],
 Am:[45,55,60,64],D7:[38,54,60,65],Bb:[34,53,57,62],Bbm:[34,53,56,61],
 Eb:[39,55,58,62],Cm:[36,51,58,62],Fm:[41,56,60,63],Bb7:[34,56,60,62],
 Ab:[44,55,60,63],A7:[45,55,61,64],Em:[40,55,59,62],G:[43,54,59,62],
 C:[36,55,59,64],Bm:[35,54,57,62],F7:[41,57,63,67],Gb:[42,58,61,65]
}
const radio={
 title:{name:'Meridian Plaza',bpm:112,
  changes:'Bb Gm Cm F7 Bb Bb7 Eb Ab Bb Gm Cm F7 Dm Gm Cm F7',
  lines:[
   'F-Bb-d-f-','g--f.d--','eb-d-c.Bb-','A---.F--',
   'F-Bb-d-f-','ab--g.f--','eb-g-bb---','ab--.f-eb-',
   'd-.f-d.Bb','c--Bb.G--','Eb-G-c-eb-','d---.c-A',
   'Bb-A-F-D-','G-Bb-d-g-','f-eb-d-c-','Bb---....']},
 opening:{name:'No One at the Desk',bpm:68,
  changes:'D9m EsD D6m Dflat9 Bmaj G9m Asus Aflat9 D9m EsD F6 Fs7 G6m Ab5 D9m Aflat9',
  lines:[
   'G--E--..','....Eb--D','A---..F-','..E-....',
   '.A-d---.','..Bb--.A-','G--E--..','..C#---..',
   'G--E--.A','..Bb-.G--','c---..A-','..F#-E-..',
   'D--.G-Bb-','A---..Eb-','E--D----','.....C#-.']},

 car:{name:'Please Remain Seated',bpm:122,changes:'F Dm Gm C7 Am D7 Gm C7',lines:[
  'c-aG.F.E','F-ac----','d.cBbA.G-','E--Gc-G-','c-ec.-GA','f#-Ac--Bb-','A.GF.D--','E.-G-.Bb-']},
 lobby:{name:'Sixteen Past Five',bpm:101,changes:'F Bb Am D7 Gm C7 F C7 F F7 Bb Bbm Am D7 Gm C7',lines:[
  '.AC-E-GA','c--A.F--','..GAc-e-','d--c.AF#-','G-BbF--D-','..EG.BbAG','A--.F---','..GED.C-',
  'A.c-e-d-','c--A.GEb-','D.FABb--A','Ab--.F-Db-','C-E.G-c-','A--.F#-A-','Bb-G-D.F-','E---.G-c']},
 office:{name:'An Extra Copy',bpm:94,changes:'Eb Cm Fm Bb7 Eb Ab Fm Bb7',lines:[
  'g-.eb-d-Bb','G--.C-D-','Eb-GAb.c--','Bb-.AbF-D-','G-Bb.d--c','eb---c-Ab-','G.F.Eb-C-','D---.FBb-']},
 management:{name:'For Internal Use',bpm:108,changes:'G Bm Em A7 Am D7 G D7',lines:[
  'B-d--.BA','F#--.D-F#-','G.B.d-e-','c#--B.A--','E.G.A-c-','A--F#.ED-','B--.GA.B','A-.F#D---']},
 late:{name:'The Last Despatch',bpm:82,changes:'Dm Am Bb A7 Dm Gm Bbm A7',lines:[
  'A---.F-E','C--.EG--','F---.D.F','E---C#---','D-.A..c-','Bb---G---','F-Db--.C-','C#---.E--']}
}
const pitchOf=n=>440*2**((n-69)/12)
for(const song of Object.values(radio)){
 song.bars=song.changes.split(' ').map(ch=>harmony[ch])
 song.notes=song.lines.flatMap(line=>{
  const notes=line.match(/[A-Ga-g][#b]?|[.-]/g)
  if(notes.length!==8)throw Error('Bad bar '+line)
  return notes.map(n=>n==='.'?0:n==='-'?-1:
   (n[0]===n[0].toUpperCase()?60:72)+[9,11,0,2,4,5,7]['ABCDEFG'.indexOf(n[0].toUpperCase())]+(n[1]==='#'?1:n[1]==='b'?-1:0))
 })
 song.cursor=0
}
function makeBank(context){
 // 64 samples, signed eight-bit amplitude. A separate seeded noise burst
 // runs through a difference filter for the soft brush on the off-beat.
 const out={}
 let seed=312,previous=0
 for(const name of ['keys','flute','bass','brush','glass','reed']){
  const size=name==='brush'?4096:64
  const b=context.createBuffer(1,size,context.sampleRate),wave=b.getChannelData(0)
  for(let i=0;i<size;i++){
   const x=i/size,a=x*2*Math.PI,tri=1-4*Math.abs(x-.5)
   let v=name==='keys'?.75*Math.sin(a)+.17*Math.sin(2*a)+.08*Math.sin(4*a):
    name==='bass'?tri:.54*Math.sin(a)-.24*tri+.22*(x<.375?.625:-.375)
   if(name==='glass')v=.73*Math.sin(a)+.18*Math.sin(3*a)+.09*Math.sin(7*a)
   if(name==='reed')v=.76*Math.sin(a)+.19*Math.sin(2*a)+.05*Math.sin(3*a)
   if(name==='brush'){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    const r=seed/4294967296-.5
    v=r-previous;previous=r
   }
   wave[i]=Math.round(v*127)/128
  }
  out[name]=b
 }
 if(nativeSwitch){
  for(const shape of ['square','triangle','sine']){
   const b=context.createBuffer(1,64,context.sampleRate),wave=b.getChannelData(0)
   for(let i=0;i<64;i++)wave[i]=shape==='square'?(i<32?1:-1):
    shape==='triangle'?1-4*Math.abs(i/64-.5):Math.sin(i*Math.PI/32)
   out[shape]=b
  }
 }
 return out
}
function phrase(context,dest,buffers,song,step,t){
 const unit=30/song.bpm,bar=Math.floor(step/8),i=step%8
 const chord=song.bars[bar],lead=song.notes[step]
 function play(name,n,delay,duration,volume,attack=.009){
  const src=context.createBufferSource(),env=context.createGain()
  src.buffer=buffers[name];src.loop=name!=='brush'
  if(src.loop)src.playbackRate.value=pitchOf(n)*64/context.sampleRate
  const start=t+delay,end=start+duration
  env.gain.setValueAtTime(0,start)
  env.gain.linearRampToValueAtTime(volume,start+attack)
  env.gain.exponentialRampToValueAtTime(volume*.17,end-.016)
  env.gain.linearRampToValueAtTime(0,end)
  src.connect(env);env.connect(dest);src.start(start);src.stop(end+.01)
 }
 if(song===radio.opening){
  // The two notes of the lift chime sound an octave lower in an empty hall.
  // A faint, slightly flat answer echoes from the other end of the runner.
  if(i===0){
   play('reed',chord[0],0,unit*7.95,.17,.14)
   play('reed',chord[0]+12.06,0,unit*6,.043,.35)
   chord.slice(1).forEach((n,k)=>play('reed',n,.06*k,unit*7.5,.064,.58+.11*k))
  }
  if(lead>0){
   play('glass',lead,0,unit*3.6,.19)
   play('keys',lead+12,0,.24,.046)
   play('glass',lead-.09,unit*1.5,unit*2.2,.047,.045)
  }
  if(i===2||i===6){
   play('brush',0,0,.038,.025)
   play('keys',i===2?74:69,0,.052,.039)
  }
  if(i===5&&bar%2)play('keys',chord[2],0,unit*2.7,.095)
  return
 }
 if(song===radio.title){
  // Sign-on theme. Walking bass, comping on the off-beats, flute over reed.
  if(i%2===0)play('bass',chord[0]+[0,7,12,10][i/2],0,unit*1.8,.2)
  if(i===1||i===5)chord.slice(1).forEach((n,k)=>play('keys',n,k*.006,unit*1.4,.07))
  if(i===0&&bar%4===0)play('glass',chord[1]+24,0,unit*6,.07,.02)
  if(lead>0){
   let len=1
   while(song.notes[step+len]===-1)len++
   play('flute',lead,0,len*unit*.94,.24)
   play('reed',lead-12,0,len*unit*.9,.08,.03)
  }
  if(i===2||i===6)play('brush',0,0,.07,.05)
  else if(i%2)play('brush',0,0,.03,.016)
  return
 }
 if(i===0||i===4)play('bass',chord[0]+(i?7:0),0,unit*2.7,.19)
 if([0,3,6].includes(i))chord.slice(1).forEach((n,k)=>play('keys',n,k*.008,unit*2.2,.066))
 if(lead>0){
  let len=1
  while(song.notes[step+len]===-1)len++
  play('flute',lead,0,len*unit*.96,.27)
  play('keys',lead+12,0,.18,.039)
 }
 if(song!==radio.late||i%2)play('brush',0,0,.078,i===2||i===6?.047:.015)
}
function currentStation(){
 if(mode==='lift'||mode==='ride')return 'car'
 if(mode==='title'||mode==='reset'||mode==='intro')return 'title'
 if(mode==='ops'&&!room)return 'late'
 if(!room||room.f===1)return 'opening'
 if(room.private)return 'management'
 return room.f<=10?'lobby':room.f<=30?'office':'late'
}
function music(){
 if(!ac||muted||ac.state!=='running')return
 const now=ac.currentTime,id=currentStation(),song=radio[id]
 if(program!==id){
  if(channel){
   channel.gain.cancelScheduledValues(now)
   channel.gain.setTargetAtTime(0,now,.035)
   const old=channel;setTimeout(()=>old.disconnect(),500)
  }
  channel=ac.createGain();channel.gain.value=0;channel.connect(bus)
  program=id;nextBeat=now;beat=song.cursor
 }
 const level=musicOff||mode==='pause'?0:voice&&!voice.paused?.055:
  mode==='note'||mode==='book'?.14:id==='car'?.62:id==='opening'||id==='title'?.42:room?.id>=200&&!room.wing?.07:.31
 if(channel.volume!==level){
  channel.volume=level;channel.gain.setTargetAtTime(level,now,.07)
 }
 if(!level)return
 if(nextBeat<now-.10)nextBeat=now
 while(nextBeat<now+.09){
  phrase(ac,channel,bank,song,beat,Math.max(now,nextBeat))
  song.cursor=beat=(beat+1)%song.notes.length
  nextBeat+=30/song.bpm
 }
}
