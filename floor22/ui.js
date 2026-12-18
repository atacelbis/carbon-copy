// Floor 22: the page. Draws the engine's view and sends choices back.
(function(){
const E=window.F22,N=window.F22NPCS
const KEY='floor22-save'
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
  h+=`<p class="place">${esc(V.place)}</p><p class="desc">${esc(V.desc)}</p>`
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
 nav.innerHTML=(V.talking?`<div class="talking">Talking to ${esc(V.talking)}</div>`:'')+'<ol>'+V.actions.map((a,i)=>
  `<li><button data-i="${i}"><span class="k">${i<9?i+1:i===9?0:''}</span>${esc(a.label)}${a.tone?`<span class="tone">[${a.tone}]</span>`:''}</button></li>`).join('')+'</ol>'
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
 if($('sheet').style.display==='flex'){if(e.key==='Escape'||e.key==='n'||e.key==='`')$('sheet').style.display='none';return}
 if(/^[0-9]$/.test(e.key)){choose(e.key==='0'?9:+e.key-1);e.preventDefault()}
 if(e.key==='n')notebook()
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
$('nb').onclick=notebook
$('newg').onclick=()=>{if(confirm('Start a new game? This week will be lost.')){G=E.newGame(Date.now()&0xffffffff);seen=0;draw()}}
window.F22G=()=>G
draw()
})()
