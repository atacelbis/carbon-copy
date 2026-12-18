// Standard Gamepad slots describe physical positions. On Nintendo pads the
// lower button is B, right is A, left is Y and top is X.
let padActive=nativeSwitch
const padLabels={E:'A',ESC:'B',M:'X',N:'Y',R:'Y',Q:'-',J:'ZL',A:'L',D:'R'}
function hint(s){
 return padActive?s.replace(/^(ESC|[EMNRQJAD])(?=  |$)/,name=>padLabels[name]):s
}
let padIndex=null,buttonsHeld=0,heldDirection='',repeatAfter=0
function dropPad(){
 padIndex=null;buttonsHeld=0;heldDirection='';repeatAfter=0
 cancelInput()
 if(padActive&&mode==='play')key('escape')
}
function controllerDirection(buttons,axes){
 for(const [i,c] of [[12,'w'],[13,'s'],[14,'a'],[15,'d']]){
  if(buttons&(1<<i))return c
 }
 const [dx,dy]=axes
 const ax=Math.abs(dx),ay=Math.abs(dy)
 if(Math.max(ax,ay)<(heldDirection ? .36 : .55))return ''
 // Avoid repeatedly turning at the boundary between axes.
 const horizontal=ax>ay||(ax===ay&&!heldDirection)
 if(heldDirection&&Math.abs(ax-ay)<.1){
  if('ad'.includes(heldDirection))return dx<0?'a':'d'
  return dy<0?'w':'s'
 }
 return horizontal?(dx<0?'a':'d'):(dy<0?'w':'s')
}
function padAction(i){
 switch(i){
  case 0:return 'escape'
  case 1:return 'e'
  case 2:return mode==='note'||mode==='lift'||mode==='ops'||day&&mode==='play'?'r':'n'
  case 3:return 'm'
  case 4:return 'a'
  case 5:return 'd'
  case 6:return 'j'
  case 8:return 'q'
  case 9:return ['play','pause'].includes(mode)?'escape':null
 }
}
function pollPad(now){
 if(!ready||!navigator.getGamepads)return
 const pads=navigator.getGamepads()
 let pad=padIndex===null?null:pads[padIndex]
 if(!pad?.connected){
  if(padIndex!==null)dropPad()
  pad=Array.from(pads).find(p=>p?.connected&&p.mapping==='standard')
  if(!pad)return
  padIndex=pad.index
 }
 let down=0
 for(let i=0;i<16;i++)if(pad.buttons[i]?.pressed)down|=1<<i
 const edge=down&~buttonsHeld
 buttonsHeld=down
 const axes=pad.axes,dir=controllerDirection(down,axes)
 if((edge||dir)&&!padActive){padActive=true;draw()}
 if(nativeSwitch&&magnify(edge,axes,dir)){
  heldDirection=dir;repeatAfter=Infinity;return
 }
 // Never repeat a confirmation, even when a new screen opens immediately.
 for(const i of [9,0,1,2,3,4,5,6,8]){
  if(!(edge&(1<<i)))continue
  if(i===9&&mode==='title'&&nativeSwitch){quitGame();return}
  const action=padAction(i)
  if(!action)continue
  if((i===4||i===5)&&!['book','lift','film','reader','code'].includes(mode))continue
  heldDirection=dir;repeatAfter=dir?Infinity:0
  input(action);return
 }
 if(!dir){heldDirection='';return}
 const fresh=dir!==heldDirection
 if(!fresh&&now<repeatAfter)return
 heldDirection=dir
 const before=mode,from=room?.id
 input(dir)
 repeatAfter=now+(mode==='play'?pace:fresh?330:128)
 if(before!==mode||from!==room?.id||!['play','lift','book','reader','film','code'].includes(mode))repeatAfter=Infinity
}
