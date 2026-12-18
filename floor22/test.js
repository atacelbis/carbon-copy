// Plays many weeks with a random player and checks the engine holds together.
const E=require('./engine.js')
let crashes=0,stats={outcomes:{},plans:{},moods:{},approaches:0,weeks:0,leavers:0,gossip:0,reconsider:0}
for(let seed=1;seed<=30;seed++){
 const G=E.newGame(seed)
 let steps=0,lastDay=-1,stuck=0
 try{
  while(G.day<26&&steps<20000){
   steps++
   const A=E.actions(G)
   if(!A.length)throw new Error('no actions at '+G.place)
   // A loose policy: head to work in the morning, go home in the evening, talk a lot.
   let i=Math.floor(Math.random()*A.length)
   const pickK=k=>A.findIndex(a=>a.k===k)
   if(!G.talk&&G.mode==='play'){
    const work=G.weekday<5&&G.t<1050,there=['recep21','typing','bullpen','outer','office','art','pantry','recep22','conf','pruitt','hensley'].includes(G.place)
    const route=work?{apt:'hall6',hall6:'lift_ard',lift_ard:'go',lobby_ard:'w86',w86:'subway',mad49:'lobby_las',lobby_las:'lift_las',lift_las:'ride21'}:{recep21:'lift_las',lift_las:'rideG',lobby_las:'mad49',mad49:'subway',w86:'lobby_ard',lobby_ard:'lift_ard',lift_ard:'go6',hall6:'apt',apt:'sleep'}
    const r=route[G.place]
    if(r&&Math.random()<.85){
     let j=-1
     if(r==='subway'||r==='sleep')j=pickK(r)
     else if(r.startsWith('ride')){j=A.findIndex(a=>a.k==='ride'&&a.f===r.slice(4));if(j<0)j=pickK('go')}
     else if(r==='go'||r==='go6'){const f=G.liftAt[G.place];j=(G.place==='lift_ard'&&((work&&f!=='1')||(!work&&f!=='6')))?A.findIndex(a=>a.k==='ride'):pickK('go')}
     else j=A.findIndex(a=>a.to===r)
     if(j>=0)i=j
    }else if(there&&Math.random()<.5){const t=pickK('talk');if(t>=0)i=t}
    if(G.weekday===4&&G.t>=880&&G.t<945&&there){const j=A.findIndex(a=>a.to==='conf'||a.to==='recep22'||(a.k==='ride'&&a.f==='22')||a.to==='lift_las');if(j>=0&&G.place!=='conf')i=j;else if(G.place==='conf')i=pickK('wait')}
   }
   if(G.talk&&process.env.NICE){const T=G.talk;if(T.stage==="opts"||T.stage==="pitch"){const pref=["sympathy","warm","formal"];let j=A.findIndex(a=>pref.includes(a.tone));const cr=A.findIndex(a=>/team|Ruth|Arthur|Frank gave/.test(a.label));if(T.stage==="pitch")j=cr>=0?cr:0;if(j>=0)i=j}else if(T.stage==="menu"&&Math.random()<.3)i=A.length-1;else if(T.stage==="vent")i=0}
   E.act(G,i)
   if(G.talk&&G.talk.kind==='approach')stats.approaches++
   if(G.day!==lastDay){lastDay=G.day;stuck=0}else if(++stuck>3000)throw new Error('stuck on day '+G.day+' at '+G.place+' '+G.t)
   for(const id in G.npcs){const m=E.mood(G.npcs[id]);stats.moods[m]=(stats.moods[m]||0)+1}
  }
  for(const l of G.log)if(/\{\w+\}/.test(l.text))throw new Error('unfilled template: '+l.text)
  for(const p of G.plans)stats.plans[p.type]=(stats.plans[p.type]||0)+1
  stats.weeks+=G.history.length;stats.attended=(stats.attended||0)+G.log.concat([]).length*0+G.history.filter(w=>w.result).length-(G.flags.missedPitch!=null?1:0);stats.wins=(stats.wins||0)+G.you.wins
  stats.leavers+=E.OFFICE.filter(id=>G.flags['left_'+id]).length
  stats.gossip+=G.hidden.filter(h=>h.includes(' told ')).length
  stats.reconsider+=G.hidden.filter(h=>h.includes('reconsidered')||h.includes('different light')).length
  JSON.parse(JSON.stringify(G))
 }catch(e){crashes++;console.log('seed',seed,e.stack.split('\n').slice(0,3).join(' | '))}
}
console.log(JSON.stringify(stats,null,1))
if(crashes){console.log(crashes+' crashed');process.exit(1)}
console.log('30 runs of 26 days passed')
