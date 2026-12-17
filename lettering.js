// Concourse. Variable widths, low crossbars and two rows below the baseline.
// Each pair is a row of ink, aligned to the right of an eight-bit register.
const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
const shapes=`
0c0c12121e2121 1e11111e11111e 1e21202020211e 3c22212121223c 1f10101e10101f
1f10101e101010 1e21202721211e 2121213f212121 01010101010101 0101010101110e
11121418141211 1010101010101f 41635555494141 21312929252321 1e21212121211e
1e11111e101010 1e21212125221d 1e11111e141211 0e11100e01110e 1f040404040404
2121212121211e 212112120c0c0c 41414955222222 21120c0c0c1221 11110a04040404 1f01020408101f
00000e010f110f 10101e1111111e 00000f1010100f 01010f1111110f 00000e111f100e
03040704040404 00000f1111110f010e 10101e11111111 01000101010101 010001010101010106
0808090a0c0a09 01010101010101 00007649494949 00001e11111111 00000e1111110e
00001e1111111e1010 00000f1111110f0101 00000704040404 0000070806010e 04040704040403
0000111111110f 000011110a0a04 00004141492a14 0000110a040a11 0000111111110f010e 00000f0102040f
0e11111111110e 01030101010101 0e11010204081f 1e01010601110e 02060a121f0202
1f101e0101110e 0608101e11110e 1f010204040808 0e11110e11110e 0e11110f01020c
`.trim().split(/\s+/)
const bits=Object.fromEntries([...alphabet].map((c,i)=>[c,shapes[i]]))
Object.assign(bits,{
 ' ':'00000000000000','.':'00000000000606',',':'00000000000408',':':'00040400040400',';':'00040400040408',
 '"':'0a0a0000000000',"'":'04040000000000','-':'0000001f000000','_':'0000000000001f',
 '/':'01010204081010','?':'0e110102040004','!':'04040404040004','+':'0004041f040400',
 '=':'00001f001f0000','(':'02040808080402',')':'08040202020408','[':'0e08080808080e',
 ']':'0e02020202020e','#':'0a0a1f0a1f0a0a','%':'19190204081313','&':'0c12140815120d',
 '*':'000a041f040a00','>':'00100804081000','<':'00010204020100','|':'04040404040404',
 '↑':'040e1504040404','↓':'04040404150e04','✓':'00000102140c04','•':'0000040e040000'
})
function ascii(s){return String(s).replace(/[“”]/g,'"').replace(/[’‘]/g,"'").replace(/[–—]/g,'-')}
const glyphs={},fontCache=new Map()
for(const [ch,hex] of Object.entries(bits)){
 const rows=hex.match(/../g).map(n=>parseInt(n,16))
 const mask=rows.reduce((m,x)=>m|x,0)
 const trim=mask?31-Math.clz32(mask&-mask):0
 const width=mask?32-Math.clz32(mask)-trim:2
 // Tabular numerals keep the moving indicators centred.
 const advance=/[0-9]/.test(ch)?6:width+1
 glyphs[ch]={rows:rows.map(r=>r>>trim),width,advance}
}
function measure(s,z=1){
 let w=0
 for(const c of ascii(s))w+=(glyphs[c]||glyphs['?']).advance
 return Math.max(0,w-1)*z
}
// One strip per ink colour keeps the console's canvas count small.
const stripWidth=Object.values(glyphs).reduce((sum,g)=>{
 g.offset=sum
 return sum+g.advance
},0)
function print(x,y,s,color=cream,z=1){
 let strip=fontCache.get(color)
 if(!strip){
  strip=surface(stripWidth,9)
  const c=strip.getContext('2d');c.fillStyle=color
  for(const {rows,width,advance,offset} of Object.values(glyphs)){
   const pad=offset+Math.floor((advance-width)/2)
   for(let j=0;j<rows.length;j++)for(let i=0;i<width;i++)
    if(rows[j]&(1<<(width-i-1)))c.fillRect(i+pad,j,1,1)
  }
  fontCache.set(color,strip)
 }
 for(const ch of ascii(s)){
  const {offset,advance}=glyphs[ch]||glyphs['?']
  ctx.drawImage(strip,offset,0,advance,9,Math.round(x),Math.round(y),advance*z,9*z)
  x+=advance*z
 }
}
function wrap(s,width){
 const out=[]
 for(const p of s.split('\n')){
  let line=''
  for(const word of p.split(' ')){
   const next=line?line+' '+word:word
   if(line&&measure(next)>width*6){out.push(line);line=word}
   else line=next
  }
  out.push(line)
 }
 return out
}
function paragraph(x,y,s,width,color=ink,line=12){
 for(const l of wrap(s,width)){print(x,y,l,color);y+=line}
 return y
}

// A larger, optically separate drawing of the logotype. All edges are
// integer runs, including the arcs of the bowls and the sloped terminal.
function wordmark(){
 function oval(x,y,w,h,c){
  for(let j=0;j<h;j++){
   const cut=Math.round(w*.5*(1-Math.sqrt(1-((2*j+1-h)/h)**2)))
   box(x+cut,y+j,w-2*cut,1,c)
  }
 }
 function ring(x,y,w,h,weight=8){
  oval(x,y,w,h,cream);oval(x+weight,y+7,w-weight*2,h-14,ink)
 }
 for(const y of [62,110]){
  ring(27,y,41,44,9);box(52,y+16,16,12,ink)
 }
 // arbon
 oval(72,73,30,21,cream);oval(80,79,14,9,ink);box(71,84,23,10,ink)
 oval(71,86,29,20,cream);box(94,82,8,23,cream);oval(79,91,15,9,ink)
 oval(110,73,16,26,cream);oval(116,81,20,23,ink)
 box(108,74,8,31,cream);box(121,73,8,8,cream)
 ring(132,73,32,33);box(132,62,8,43,cream)
 ring(167,73,33,33)
 oval(205,73,30,26,cream);oval(213,80,14,23,ink);box(213,87,14,18,ink)
 box(205,74,8,31,cream);box(227,85,8,20,cream)
 // opy
 ring(71,121,33,33);ring(108,121,32,33);box(108,122,8,43,cream)
 for(let j=0;j<43;j++){
  if(j<32)box(141+Math.round(j*.38),122+j,9,1,cream)
  box(165-Math.round(j*.40),122+j,9,1,cream)
 }
 box(145,159,10,6,cream);box(181,144,9,9,red)
}
