// Floor 22: the page. Draws the engine's view and sends choices back.
(function(){
const E=window.F22,N=window.F22NPCS
const KEY='floor22-save'
const TONES={warm:'Warm',joke:'Joke',formal:'Formal',flatter:'Flatter',blunt:'Blunt',sympathy:'Kind'}
let G=load()||E.newGame(Date.now()&0xffffffff)
let seen=0 // log lines from before the last choice are dimmed
const $=id=>document.getElementById(id)
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))

function load(){try{const s=JSON.parse(localStorage.getItem(KEY));return s&&s.v===1?s:null}catch(e){return null}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(G))}catch(e){}}

function bar(label,v,cls){return `<span class="bar ${cls}">${label}<i><b style="width:${v}%"></b></i></span>`}
function draw(){
 const V=E.view(G)
 $('when').textContent=V.date+' · '+V.time
 $('bars').innerHTML=bar('Energy',V.you.energy,'')+bar('Stress',V.you.stress,'stress')+bar('Home life',V.you.home,'home')+`<span>$${V.you.money}</span>`
 let h=''
 if(V.mode==='weekend')h+=`<p class="place">The weekend</p>`
 else{
  h+=`<p class="where">${esc(V.where)}</p><p class="place">${esc(V.place)}</p><p class="desc">${esc(V.desc)}</p>`
  if(V.people.length)h+=`<div class="people">${V.people.map(p=>`<p>${esc(p)}</p>`).join('')}</div>`
 }
 h+='<div id="log">'
 V.log.slice(-40).forEach((l,i,arr)=>{
  const old=V.log.length-arr.length+i<seen?' old':''
  if(!l.who)h+=`<p class="narr${old}">${esc(l.text)}</p>`
  else if(l.who==='you')h+=`<p class="you${old}">${esc(l.text)}</p>`
  else h+=`<p class="npc${old}"><b>${esc(N.NPCS[l.who].short.toUpperCase())}</b>${esc(l.text)}</p>`
 })
 h+='</div>'
 $('main').innerHTML=h
 $('main').scrollTop=$('main').scrollHeight
 const nav=$('nav')
 nav.className=V.talking?'talk':''
 const HEAD={people:'People here',go:'Go',do:'Do'}
 let out=`<div class="prompt">${esc(V.prompt)}</div>`,group=null
 V.actions.forEach((a,i)=>{
  if(i===0||a.g!==group){if(i>0)out+='</ol>';group=a.g;out+=(HEAD[a.g]?`<div class="group">${HEAD[a.g]}</div>`:'')+'<ol>'}
  out+=`<li><button data-i="${i}" class="${a.k==='back'?'back':''}"><span class="k">${i<9?i+1:i===9?0:''}</span>${a.tone?`<span class="tone t-${a.tone}">${TONES[a.tone]}</span>`:''}${esc(a.label)}</button></li>`
 })
 nav.innerHTML=out+'</ol>'
 save()
}
function choose(i){
 const A=E.view(G).actions;if(!A[i])return
 seen=G.log.length
 E.act(G,i)
 if(G.log.length<seen)seen=0
 draw()
}
$('nav').addEventListener('click',e=>{const b=e.target.closest('button');if(b)choose(+b.dataset.i)})
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if($('sheet').style.display==='flex'){if(e.key==='Escape'||e.key==='n'||e.key==='h'||e.key==='`')$('sheet').style.display='none';return}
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
<p>Everything is a numbered choice at the bottom of the page. Press its number key, or click it.</p>
<p><b>Getting about.</b> Choose a door, the lift or the subway. People come and go on their own timetable, so a room can be empty at 8.30 and busy at 9.15. Waiting passes a quarter of an hour.</p>
<p><b>Talking takes two steps.</b> First choose what to talk about: small talk, work, gossip, a favour. Then choose how to say it. Each answer has a tone: warm, joke, formal, flatter, blunt or kind. The same words go down well with one person and badly with another, or with the same person on a bad day. Watch how they look when you walk in.</p>
<p>After they reply, you're back at step 1. Choose <b>Say goodbye</b> to finish, or <b>Back</b> to change the subject.</p>
<p><b>Sometimes people come to you.</b> Then there's only step 2: answer them.</p>
<p><b>Your week.</b> Write the copy at your desk and get Arthur to do the boards. The pitch is Friday at three, in the conference room on 22. Go home at a decent hour now and then.</p>
<p><b>N</b> opens your notebook: your impressions of people, promises you've made, rumours you've heard. <b>H</b> shows this page again.</p>`)}
$('nb').onclick=notebook
$('hp').onclick=help
$('newg').onclick=()=>{if(confirm('Start a new game? This week will be lost.')){G=E.newGame(Date.now()&0xffffffff);seen=0;draw()}}
window.F22G=()=>G
draw()
if(!localStorage.getItem('floor22-helped')){localStorage.setItem('floor22-helped','1');help()}
})()
