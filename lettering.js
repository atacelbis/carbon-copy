// Meridian 5. Seven scan lines per glyph. Each pair of hex digits is one row.
const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
const shapes = `
0e11111f111111 1e11111e11111e 0f10101010100f 1e11111111111e 1f10101e10101f
1f10101e101010 0e11101711110f 1111111f111111 0e04040404040e 0702020202120c
11121418141211 1010101010101f 111b1515111111 11191915131311 0e11111111110e
1e11111e101010 0e11111115120d 1e11111e141211 0f10100e01011e 1f040404040404
1111111111110e 111111110a0a04 1111111515150a 11110a040a1111 11110a04040404 1f01020408101f
00000e010f110f 10101e1111111e 00000f1010100f 01010f1111110f 00000e111f100f
0609081e080808 000f11110f010e 10101e11111111 04000c0404040e 0200060202120c
101011121c1211 0c04040404040e 00001a15151515 00001e11111111 00000e1111110e
001e11111e1010 000f11110f0101 00001619101010 00000f100e011e 08081e08080906
0000111111110f 00001111110a04 0000111115150a 0000110a040a11 001111110f010e 00001f0204081f
0e11131519110e 040c040404040e 0e11010204081f 1e01010e01011e 02060a121f0202
1f10101e01011e 0e10101e11110e 1f010204080808 0e11110e11110e 0e11110f01010e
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
const fontCache=new Map()
function print(x,y,s,color=cream,z=1){
 s=ascii(s)
 let tiles=fontCache.get(color)
 if(!tiles){
  tiles={}
  for(const [ch,rows] of Object.entries(bits)){
   const g=document.createElement('canvas');g.width=5;g.height=7
   const c=g.getContext('2d');c.fillStyle=color
   for(let j=0;j<7;j++)for(let i=0;i<5;i++)if((parseInt(rows.slice(2*j,2*j+2),16)>>(4-i))&1)c.fillRect(i,j,1,1)
   tiles[ch]=g
  }
  fontCache.set(color,tiles)
 }
 for(const ch of s){ctx.drawImage(tiles[ch]||tiles['?'],Math.round(x),Math.round(y),5*z,7*z);x+=6*z}
}
function wrap(s,width){
 const out=[]
 for(const p of s.split('\n')){
  let l=''
  for(const w of p.split(' ')){
   if(l.length+w.length+1>width){out.push(l);l=''}
   l+=l?' '+w:w
  }
  out.push(l)
 }
 return out
}
function paragraph(x,y,s,width,color=ink,line=12){
 for(const l of wrap(s,width)){print(x,y,l,color);y+=line}
 return y
}
