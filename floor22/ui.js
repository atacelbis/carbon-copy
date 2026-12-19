// Floor 22: the page. Draws the engine's view, the map and the conversation
// screen, and sends choices back.
(function(){
const E=window.F22,N=window.F22NPCS,V=window.F22View
const KEY='floor22-save'
const TONES={warm:['Warm','friendly, open'],joke:['Joke','light, teasing'],formal:['Formal','proper, correct'],flatter:['Flatter','laying it on'],blunt:['Blunt','straight, no padding'],sympathy:['Kind','gentle, understanding']}
let G=load()||E.newGame(Date.now()&0xffffffff)
let seen=0,busy=false // seen: the number of the last line before your latest choice
const $=id=>document.getElementById(id)
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))
const view=V.create($('map'))

function load(){try{const s=JSON.parse(localStorage.getItem(KEY));return s&&s.v===1?s:null}catch(e){return null}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(G))}catch(e){}}

function bar(label,v,cls){return `<span class="bar ${cls}">${label}<i><b style="width:${v}%"></b></i></span>`}
function lineHTML(l,old,conv){
 const o=old?' old':''
 if(!l.who)return `<p class="narr${o}">${esc(l.text)}</p>`
 if(l.who==='you')return `<p class="you${o}">${esc(l.text)}</p>`
 return conv?`<p class="npc${o}">${esc(l.text)}</p>`:`<p class="npc${o}"><b>${esc(N.NPCS[l.who].short.toUpperCase())}</b>${esc(l.text)}</p>`
}
// What happened since your last choice is shown plainly. Everything before it
// goes into a small scrolling log above, so it's there if you want it.
function split(lines,conv){
 const old=lines.filter(l=>(l.n||0)<=seen),now=lines.filter(l=>(l.n||0)>seen)
 let h=''
 if(old.length)h+=`<details class="earlier"><summary>Earlier (${old.length})</summary><div class="scroll">`+old.map(l=>lineHTML(l,false,conv)).join('')+'</div></details>'
 h+=`<div class="now">`+now.map(l=>lineHTML(l,false,conv)).join('')+'</div>'
 return h
}
const money=v=>(v<0?'−':'')+'$'+Math.abs(v).toFixed(2)
function arrow(a,b,goodUp){if(Math.abs(a-b)<2)return `<span class="ok">${b} (same)</span>`;const up=b>a,good=up===goodUp;return `<span class="${good?'good':'bad'}">${a} → ${b}</span>`}
function ledger(N2){
 let h=`<div class="ledger"><h2>END OF THE DAY</h2><p class="sub">${esc(N2.date)} · in bed at ${esc(N2.bedtime)}</p>`
 h+='<h3>Money</h3><table>'
 h+=`<tr><td>In your pocket this morning</td><td class="n">${money(N2.start)}</td></tr>`
 for(const [k,v,c] of N2.ledger)h+=`<tr><td>${esc(k)}${c>1?' ×'+c:''}</td><td class="n ${v<0?'bad':'good'}">${v<0?'−':'+'}$${Math.abs(v).toFixed(2)}</td></tr>`
 if(!N2.ledger.length)h+='<tr><td class="ok">Nothing spent.</td><td></td></tr>'
 h+=`<tr class="total"><td>Tonight</td><td class="n">${money(N2.end)}</td></tr></table>`
 h+='<h3>People</h3>'
 h+=N2.talks.length?N2.talks.map(x=>`<p>${esc(x.name)}: <span class="${x.tone}">${esc(x.verdict)}</span>${x.count>1?` <span class="ok">(${x.count} exchanges)</span>`:''}</p>`).join(''):'<p class="ok">You didn\'t really talk to anyone.</p>'
 h+=`<h3>Work</h3><p>Drawings for ${esc(N2.work.acct)}: ${arrow(N2.work.copy[0],N2.work.copy[1],true)}. Model: ${arrow(N2.work.art[0],N2.work.art[1],true)}.</p>`
 h+=`<h3>You</h3><p>Energy ${arrow(N2.you.energy[0],N2.you.energy[1],true)} · Stress ${arrow(N2.you.stress[0],N2.you.stress[1],false)} · Home life ${arrow(N2.you.home[0],N2.you.home[1],true)}</p>`
 if(N2.notes.length)h+='<h3>Notes</h3>'+N2.notes.map(n=>`<p>${esc(n)}</p>`).join('')
 return h+'</div>'
}
function draw(){
 const V2=E.view(G)
 $('when').textContent=V2.date+' · '+V2.time
 $('bars').innerHTML=bar('Energy',V2.you.energy,'')+bar('Stress',V2.you.stress,'stress')+bar('Home life',V2.you.home,'home')+`<span>$${V2.you.money}</span>`
 let h=''
 if(V2.conv){
  // The conversation screen: who, how they look, what's been said, how it landed.
  const C=V2.conv
  h+=`<div class="who"><canvas id="face" width="96" height="96"></canvas><div><h2>${esc(C.name)}</h2><p class="role">${esc(C.role)}</p><p class="cue">${esc(C.cue)}</p></div></div><div class="lines">`
  h+=split(C.lines,true)+'</div>'
  if(C.last){
   const pips={delighted:'●●●●●',pleased:'●●●●○',neutral:'●●●○○',cool:'●●○○○',offended:'●○○○○',furious:'○○○○○',hidden:'? ? ?'}[C.last.out]
   h+=`<p class="reaction r-${C.last.out}"><span class="pips">${pips}</span><b>${esc(C.last.verdict)}</b>${esc(C.last.cue)}</p>`
  }
 }else if(V2.night){
  h+=ledger(V2.night)
 }else if(V2.mode==='weekend'){
  h+=`<p class="place">The weekend</p><div id="log">`+V2.log.map(l=>lineHTML(l,false)).join('')+'</div>'
 }else{
  h+=`<p class="where">${esc(V2.where)}</p><p class="place">${esc(V2.place)}</p><p class="desc">${esc(V2.desc)}</p>`
  if(V2.people.length)h+=`<div class="people">${V2.people.map(p=>`<p>${esc(p)}</p>`).join('')}</div>`
  h+='<div id="log">'+split(V2.log,false)+'</div>'
 }
 $('main').innerHTML=h
 if(V2.conv)V.portrait($('face'),V2.conv.id,V2.conv.mood)
 $('main').scrollTop=0
 document.querySelectorAll('.earlier .scroll').forEach(e=>e.scrollTop=e.scrollHeight)
 drawNav(V2)
 save()
}
function key(i){return i<9?i+1:i===9?0:''}
function drawNav(V2){
 const nav=$('nav'),T=G.talk
 let out=`<div class="prompt">${esc(V2.prompt)}</div>`
 if(T&&T.stage==='menu'){
  // Step 1: subjects as cards. Personal subjects and showdowns stand out.
  const note={favor:'once a day',gossip:'rumours, schemes',how:'needs some trust',vent:'it may get back to them',praise:'their rivals may hear'}
  out+='<ol class="cards">'+V2.actions.map((a,i)=>{
   const cls=a.topic==='personal'?'personal':['warn','confront','record'].includes(a.topic)?'special':a.topic==='bye'?'bye':''
   return `<li><button data-i="${i}" class="${cls}"><span class="k">${key(i)}</span>${esc(a.label)}${note[a.topic]?`<small>${note[a.topic]}</small>`:''}${cls==='personal'?'<small>personal</small>':''}</button></li>`
  }).join('')+'</ol>'
 }else if(T){
  // Step 2: answers, each with its tone.
  out+='<ol class="answers">'+V2.actions.map((a,i)=>`<li><button data-i="${i}" class="${a.k==='back'?'back':''}"><span class="k">${key(i)}</span>${a.tone?`<span class="tone t-${a.tone}">${TONES[a.tone][0]}<small>${TONES[a.tone][1]}</small></span>`:''}<span>${esc(a.label)}</span></button></li>`).join('')+'</ol>'
 }else{
  const HEAD={people:'People here',go:'Go',do:'Do'}
  let group=null
  V2.actions.forEach((a,i)=>{
   if(i===0||a.g!==group){if(i>0)out+='</ol>';group=a.g;out+=(HEAD[a.g]?`<div class="group">${HEAD[a.g]}</div>`:'')+'<ol>'}
   out+=`<li><button data-i="${i}"><span class="k">${key(i)}</span>${esc(a.label)}</button></li>`
  })
  out+='</ol>'
 }
 nav.innerHTML=out
 nav.className=busy?'busy':''
}
async function choose(i){
 if(busy){view.skip();return}
 const A=E.view(G).actions;if(!A[i])return
 seen=G.logN||0
 E.act(G,i)
 // Nick walks first; the words come when he gets there.
 busy=true;$('nav').className='busy'
 await view.show(G)
 busy=false
 draw()
}
$('nav').addEventListener('click',e=>{const b=e.target.closest('button');if(b)choose(+b.dataset.i)})
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if($('sheet').style.display==='flex'){if(['Escape','n','h','`'].includes(e.key))$('sheet').style.display='none';return}
 if(busy){view.skip();return}
 if(/^[0-9]$/.test(e.key)){choose(e.key==='0'?9:+e.key-1);e.preventDefault()}
 if(e.key==='n')notebook()
 if(e.key==='h')help()
 if(e.key==='`')debug()
})
function sheet(html){$('card').innerHTML=html+'<p style="margin-top:14px;font-size:12px;color:#6d6457">Esc to close</p>';$('sheet').style.display='flex'}
$('sheet').addEventListener('click',e=>{if(e.target.id==='sheet')$('sheet').style.display='none'})
function notebook(){
 const B=E.notebook(G)
 sheet(`<h2>NOTEBOOK</h2>${B.people.length?B.people.map(p=>`<p>${esc(p)}</p>`).join(''):'<p>You haven\'t really met anyone yet.</p>'}<h2 style="margin-top:16px">NOTES</h2>${B.notes.map(p=>`<p>${esc(p)}</p>`).join('')}`)
}
function debug(){
 const D=E.debug(G)
 sheet(`<h2>WHAT YOU CAN'T SEE</h2><pre>${esc(D.rows.join('\n'))}</pre><h2>SCHEMES</h2><pre>${esc(D.plans.join('\n')||'None running.')}</pre><h2>LATELY, OUT OF SIGHT</h2><pre>${esc(D.hidden.join('\n'))}</pre>`)
}
function help(){sheet(`<h2>HOW TO PLAY</h2>
<p>You don't steer Nick. Every choice is numbered on the right: press its number or click it, and Nick walks there on the map. Press any key to skip a walk.</p>
<p><b>Getting about.</b> Choose a door, the lift or the subway. Choice 1 always moves you on; the way back is listed last. People keep their own hours, so a room can be empty at 8.30 and busy at 9.15. Waiting passes a quarter of an hour.</p>
<p><b>Talking takes two steps.</b> First pick a subject card: small talk, work, gossip, a favour. Gold cards are personal subjects they'll only raise with people they like or trust. Then pick an answer. Each answer is tagged with its tone, and the tone matters as much as the words. The same line goes down well with one person and badly with another, or with the same person on a bad day. Watch the portrait and the line under it.</p>
<p>After each answer you'll see how it landed: pleased, cooler, stiff. Proud people like Mr Pruitt may give nothing away. Choose <b>Say goodbye</b> to finish, or <b>Back</b> to change the subject.</p>
<p><b>Sometimes people come to you.</b> Then you just answer.</p>
<p><b>Your week.</b> Work on the drawings at your desk and get Arthur to build the model. Hand your structural sums to the 704 on floor 20 and the printout is back next morning. The client presentation is Friday at three, in the conference room on 22. Go home at a decent hour now and then.</p>
<p><b>N</b> opens your notebook: impressions of people, promises, rumours. <b>H</b> shows this page again.</p>`)}
$('nb').onclick=notebook
$('hp').onclick=help
$('newg').onclick=async()=>{if(confirm('Start a new game? This week will be lost.')){G=E.newGame(Date.now()&0xffffffff);seen=0;await view.show(G,{animate:false});draw()}}
window.F22G=()=>G
window.F22Busy=()=>busy
window.F22Draw=()=>draw()
seen=Math.max(0,(G.logN||0)-3)
view.show(G,{animate:false}).then(draw)
draw()
if(!localStorage.getItem('floor22-helped')){localStorage.setItem('floor22-helped','1');help()}
})()
