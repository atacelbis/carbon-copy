"""CARBON COPY   |   Native pixel drawings, one diamond per module."""
from PIL import Image, ImageDraw
import math, random, json, os, base64, io
from pathlib import Path
os.chdir(Path(__file__).parent)
pal="""10151d 171e28 202935 303947 46505b 626b70 889091 a4ada8
464344 70665c 948575 b6a790 d1c3aa e7d9ba f6ebcc fff7db
392732 633338 91403b b74b3e d1654c e28d66 edae72 ffd889
1d313c 2a4553 375e71 49788a 6995a2 92b6b7 b7cfc3 d6ded0
20383a 315153 416e6b 568e82 74aa94 a2c7a6 c8d7a5 f9df8b
352831 603c38 845440 a3704d c29060 deb37b eac492 f3d59c""".split()
P=[tuple(bytes.fromhex(x)) for x in pal]
def color(c):return P[c] if isinstance(c,int) else c
def blend(a,b,t):return tuple(round(u+(v-u)*t) for u,v in zip(color(a),color(b)))
def canvas(w=50,h=90,bg=None):
 global im,d
 im=Image.new('RGBA',(w,h),color(bg));d=ImageDraw.Draw(im)
def rect(x,y,w,h,c):
 if w>0 and h>0:d.rectangle((x,y,x+w-1,y+h-1),color(c))
def dot(x,y,c):d.point((x,y),color(c))
def line(x,y,a,b,c):d.line((x,y,a,b),color(c))
def oval(x,y,w,h,c):d.ellipse((x,y,x+w-1,y+h-1),color(c))
def shape(x,y,rows,cs):
 for j,row in enumerate(rows.split('/')):
  for i,k in enumerate(row):
   if k!='.':dot(x+i,y+j,cs[int(k,16)])
# Uppercase 3x5 printer alphabet
abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-:/?+!'
glyph='25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 57775 25552 65644 25573 65655 34216 72222 55557 55552 55775 55255 55222 71247 75557 26227 71247 71217 55711 74616 34757 71122 75757 75716 00002 00700 02020 11244 71202 02720 22202'.split()
def text(x,y,s,c,sz=1):
 for k in s:
  if k in abc:
   for j,row in enumerate(glyph[abc.index(k)]):
    for i in range(3):
     if int(row)&(4>>i):rect(x+i*sz,y+j*sz,sz,sz,c)
  x+=4*sz
assets={}
def put(name,mirror=False):
 assets[name]=im.copy()
 if mirror:assets[name+'_L']=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
def origin(x,y,h):return 25+x-y,63+(x+y)//2-h
def face(x,y,h,w,ht,c,left=False):
 for i in range(w):
  u,v=origin(x if left else x+i,y+i if left else y,h)
  rect(u-int(left),v,1,ht,c)
def top(x,y,h,w,l,c):
 for i in range(w):
  for j in range(l):
   a,b=origin(x+i,y+j,h)
   rect(a-1,b,2,1,c)
def block(x,y,z,w,l,h,a,b,c):
 face(x,y+l,z+h,w+1,h,b);face(x+w,y,z+h,l,h,c,True)
 top(x,y,z+h,w,l,a)
def deskleg(x,y,h):block(x,y,0,1,1,h,6,2,1)
def floor():
 # Stair edges share a single scan line on the short (12px) half-step.
 for n,a,b in [('ivory',11,12),('mist',6,7),('petrol',26,27),('rust',18,19),('slate',3,4),('cold',5,6)]:
  canvas()
  for x in range(50):
   r=max(24-x,x-25)
   y=63+r//2
   rect(x,y,1,76+(24-r)//2-y,b)
   dot(x,y,blend(a,b,.47))
  put('floor_'+n)
def wall(n):
 canvas()
 def f(x,z,w,h,c):face(x,2,z,w,h,c)
 block(0,0,0,25,2,58,6,12,3)
 f(0,58,25,2,2);f(0,56,25,2,10);f(0,4,25,4,2);f(0,5,25,1,5)
 f(0,55,1,50,8);f(1,54,1,49,13)
 if n in ('glass','transom'):
  deep=32 if n=='glass' else 12
  f(0,55,25,deep,2)
  for i in range(2,25):
   f(i,53,1,deep-4,25 if deep==12 else (27 if i%4 else 26))
   f(i,52-i//6,1,2 if deep==12 else 7,26 if deep==12 else 28)
   if deep>12:f(i,38-i//3,1,1,29)
  if deep>12:f(12,54,2,deep-1,3)
  else:
   f(2,53,22,1,4);f(3,51,6,1,7);f(0,43,1,39,2)
   f(2,42,23,37,blend(12,31,.54));f(2,42,23,1,7)
  f(0,55-deep,25,1,5)
 if n in ('door','locked','open'):
  f(1,47,23,47,1);f(2,46,21,46,4)
  if n!='open':
   f(3,45,19,45,42);f(4,44,17,42,43)
   f(5,41,15,15,8);f(6,40,13,13,25)
   for i in range(4):f(6+i*3,38-i,2,4,27)
   f(6,27,13,1,44);f(5,18,2,8,41);f(5,17,5,2,11);f(5,17,4,1,14);f(4,3,17,3,5)
  else:f(2,46,21,46,0);f(2,2,21,2,23)
  f(6,53,13,5,1);f(7,52,11,3,18 if n=='locked' else 34)
  f(8,51,9,1,21 if n=='locked' else 37)
 if n=='vent':
  f(4,48,17,13,9)
  for i in range(5):f(5,46-2*i,15,1,3)
  f(10,30,9,11,13);f(10,30,9,2,19);f(11,26,6,1,8);f(11,24,5,1,10);f(11,22,3,1,10)
 if n=='clock':
  oval(26,26,16,17,2);oval(27,27,14,15,14)
  for a,b in [(28,34),(39,34),(34,28),(34,40)]:dot(a,b,9)
  line(34,34,34,29,2);line(34,34,38,36,2);dot(34,34,19)
 if n.startswith('id'):
  f(0,54,25,49,18)
  for i in range(5,20):
   for j,row in enumerate(glyph[abc.index(n[-1])]):
    if int(row)&(4>>((i-5)//5)):f(i,46-j*5,1,5,13)
  f(6,15,13,1,20);f(6,12,8,1,20)
 if n=='light':
  block(2,2,43,21,2,5,5,2,3);face(3,4,47,19,3,15);f(3,42,18,2,14)
 if n.startswith('signal'):
  j=int(n[-1])
  f(0,56,25,52,1);f(1,55,24,49,24);f(1,23,24,16,2)
  rail=[19,35,43][j]
  for z in [30,44]:f(0,z,25,1,rail)
  for i in [3,12,21]:
   f(i,44,1,15,rail)
   for t in range(4):
    f(i,42-3*t,1,1,[20,37,23,8,9][(t+j+i)%5])
  f(0,26,25,1,9);f(4,37,8,1,rail);f(13,33,8,1,rail);f(3,19,19,2,1)
  for i in range(7):
   f(4+2*i,19,1,1,[20,5,23,8,21][(i*i+j)%5])
   f(4+2*i,14,1,2,3);f(4+2*i,13,1,1,6 if i%3 else 10)
  f(3,51,6,1,6);f(10,51,2,1,20)
  if j==1:
   f(5,53,15,6,0)
   for i in range(4):
    f(7+i*3,52,2,1,20);f(8+i*3,51,1,3,19)
 # One exposed strip of the luminous ceiling along the rear wall.
 if n.startswith('signal') or n=='transom':
  block(0,0,57,25,7,1,3,2,2)
  for i in (1,13):top(i,1,58,10,5,31)
  face(1,7,57,23,1,7)
 put('wall_'+n,True)
def cabinet(n):
 canvas()
 def f(x,z,w,h,c):face(x,16,z,w,h,c)
 blue=n in ('tape','cpu','core')
 block(3,2,0,19,13,4,3,2,1)
 block(1,1,4,23,15,38,12,11,9)
 top(2,2,42,21,13,13)
 for i in range(5):top(5,4+i*2,42,13,1,10)
 f(2,41,21,35,26 if blue else 5)
 f(2,41,21,3,27 if blue else 6)
 f(2,7,21,1,4);f(3,40,7,1,14);f(20,40,1,1,21)
 for i in range(4):face(24,5,14-i*2,7,1,8,True)
 if n=='tape':
  f(2,37,21,21,1);f(3,36,19,19,3)
  line(12,45,14,54,11);line(30,53,27,61,11);line(14,54,27,61,11)
  for x,y in ((12,39),(22,44)):
   oval(x,y,10,11,1);oval(x,y,9,10,12);rect(x+3,y,3,1,15);oval(x+1,y+1,7,8,9)
   rect(x+3,y+4,3,2,2);rect(x+4,y+1,2,2,13);rect(x+1,y+6,2,2,13);rect(x+6,y+6,2,2,13)
  f(3,15,19,5,2);f(4,14,5,1,23);f(17,14,2,2,20);f(14,14,2,2,6)
 elif n in ('cpu','core'):
  for j in range(4):
   z=37-j*7;f(3,z,19,6,1);f(4,z-1,17,1,4)
   for k in range(8):f(5+k*2,z-4,1,1,[23,20,36,4,4,14,5][(k*k+j*2+k*j)%7])
  if n=='core':
   block(8,5,42,8,6,2,4,2,1);oval(23,21,8,8,18);rect(24,22,6,4,20);rect(25,22,3,2,23)
 elif n=='cards':
  for j in range(6):
   for i in range(3):
    x=4+i*6;z=37-j*5;f(x,z,5,4,43 if j%2 else 42);f(x+1,z,3,1,13);f(x+1,z-2,3,1,1)
 elif n=='files':
  for j in range(4):
   z=37-j*7;f(3,z,19,6,34);f(8,z-1,8,1,13);f(8,z-3,9,2,1);f(9,z-4,7,1,6)
 elif n=='bank':
  for j in range(3):
   z=37-j*10;f(3,z,19,9,10);f(4,z-1,17,7,12);f(5,z-2,7,3,1);f(16,z-3,3,2,19)
 put(n,True)
def object_tile(n):
 canvas()
 if n.startswith('divider'):
  block(0,1,0,25,2,26,6,3,1);face(1,3,25,23,22,27 if n=='divider' else 19)
  face(1,3,25,23,9,29);face(1,3,15,23,1,4);face(2,3,24,7,1,30)
  for x in [1,23]:block(x,0,0,1,6,2,5,3,2)
 if n in ('desk','phone','reader','printer'):
  for x in [3,21]:
   for y in [4,15]:deskleg(x,y,14)
  block(1,2,13,23,15,2,44,42,41)
  block(2,3,4,8,13,9,9,42,8);face(3,16,10,6,1,11);face(2,16,8,8,1,41)
  if n=='phone':
   block(4,5,15,9,8,4,20,18,17);oval(21,50,7,4,1);oval(23,51,3,2,13)
   block(3,5,19,11,3,2,19,18,17)
   for x in (3,12):block(x,5,18,2,4,3,20,18,17)
   top(14,7,15,7,8,14);top(15,10,15,4,1,9);top(15,12,15,3,1,9)
  if n=='desk':
   top(5,8,15,9,7,14);top(6,9,15,6,1,9);top(6,11,15,4,1,10)
   block(15,7,15,6,8,4,4,2,1);top(16,10,19,4,3,6);face(16,15,18,4,1,14)
   face(15,8,25,6,6,14);face(16,8,22,4,1,10)
   block(4,4,15,2,2,10,6,3,1);block(1,3,25,10,5,3,35,33,32);face(2,8,25,8,1,23)
  if n in ('reader','printer'):
   block(1,3,15,23,10,15,13,11,9);face(2,13,29,21,12,2)
   face(4,13,26,17,3,6);face(6,13,25,13,1,0)
   if n=='printer':
    face(6,14,24,13,12,14)
    for j in range(5):face(7,14,22-j*2,7+j%3,1,10)
   else:block(5,5,30,14,6,4,14,11,9)
   for k in range(9):top(4+k*2,14,15,1,2,19 if k==8 else 3)
 if n in ('console','gauge'):
  # Angled instrument fascia. Banks share a worktop when placed end to end.
  block(9,4,0,7,12,15,4,2,1)
  block(0,2,14,25,19,3,15,7,6)
  block(0,2,17,25,6,14,15,12,7)
  for z in range(31,17,-1):
   y=8+(31-z)//4
   face(0,y,z,25,2,15)
   for lo,w in ([(4,17)] if n=='console' else [(2,6),(10,6),(18,6)]):
    if 21<=z<=29:
     face(lo,y,z,w,1,1)
     if 23<=z<=28:face(lo+1,y,z,w-2,1,34 if n=='console' else 14)
     if n=='gauge' and 24<=z<=26:face(lo+3,y,z,1,1,8)
     if n=='console' and z==25:
      for q in range(11):face(7+q,y,z+([0,0,0,1,2,-1,-1,0,0,0,0][q]),1,1,38)
    if z==19:face(lo,y,z,w,1,4)
  for i in range(7):
   for j in range(3):top(2+3*i,12+3*j,17,2,1,([19,26,9,5,18,35,5][i] if j==2 else 5))
  face(0,21,17,25,1,13)
  for i,c in enumerate([19,26,9,5,18,35,5]):face(2+i*3,19,18,2,1,c)
 if n.startswith('chair'):
  for x in (6,17):
   for y in (5,15):deskleg(x,y,8)
  a=[20,18,17] if n=='chair' else [28,26,25]
  block(5,4,8,14,14,2,*a);block(5,4,10,14,3,11,*a)
  face(6,7,20,12,1,a[0]);face(6,7,11,12,1,a[2])
 if n=='plant':
  block(7,7,0,11,11,10,8,11,9);block(6,6,9,13,13,2,8,12,10)
  for i in range(11):
   x=25+int(12*math.sin(i*3.8));y=38+(i*7)%19
   line(25,65,x,y,32);line(x,y,x+3,y+7,34+i%3);line(x-1,y+1,x+2,y+10,33+i%3)
 if n=='paper':
  top(6,7,0,12,9,14);top(7,11,0,8,1,9);top(7,9,0,6,1,19);top(7,13,0,5,1,10)
 put(n,True)
def scientist(back,step):
 canvas()
 # 19 x 41, side-parted hair, tortoiseshell frames, coat, pass and oxblood tie.
 cs=[0,2,3,7,43,45,31,13,14,10,19,12,27,42,44,15]
 head=[
 '......0000000......',
 '....00111111100....',
 '...0111222221110...',
 '..011222333221110..',
 '..011122211111110..',
 '..011111111111110..',
 '..001111111111100..',
 '...0111111111110...',
 '...4011111111104...',
 '...4000111110004...',
 '....d400000004d....',
 '.....dd444444d.....',
 '.....0bbbbbbb0.....',
 '.....0b788887b0....'] if back else [
 '......0000000......',
 '....00111111100....',
 '...0111222221110...',
 '..011222333221110..',
 '..011111122111110..',
 '..0111111deeeee40..',
 '..01111dde5555550..',
 '..011114ee55d5d50..',
 '...010000000000000.',
 '...4e010f61010f610.',
 '...4d410661e106610.',
 '....d4e0000e50000..',
 '.....d4ee5555540...',
 '......d4ee44450....',
 '.......d444440.....']
 for x,dx in [(19,step),(26,-step)]:
  rect(x,64,4,7,1);rect(x+dx,69,4,5,1);rect(x+dx+1,69,1,4,3)
  rect(x+dx,73,5,2,0);rect(x+dx+2,73,2,1,4)
 coat=[
 '....03777788730....',
 '..037788888888730..',
 '.03778888888888830.',
 '.037b7888888888870.',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '0377b7788888888b770',
 '03bb97788888888bbb0',
 '04e49778888888894e0',
 '.044b7788888888b40.',
 '...0b7777777777b0..',
 '...033bbbbbbbbb30..']
 shape(15,49,'/'.join(coat),cs)
 shape(15,34,'/'.join(head),cs)
 if not back:
  shape(21,49,'b702207b/87f00f78/8b7aa7b8/87baab78/887aa788/887aa788/887aa788/887aa788/88700788/88777888',cs)
  rect(27,54,3,4,27);rect(27,55,3,1,31);dot(28,53,4)
  rect(21,59,3,1,11);rect(27,59,3,1,11);rect(25,58,1,6,12)
  for j in (59,62):dot(26,j,9)
 else:
  rect(24,51,1,13,12);rect(21,57,8,2,12);rect(21,57,8,1,13);dot(24,57,9)
 put(('back' if back else 'front')+str(step+1),True)

floor()
for n in ['transom','signal0','signal1','signal2','plaster','glass','door','locked','open','clock','vent','id1','id2','id3','light']:wall(n)
for n in ['tape','cpu','core','cards','bank','files']:cabinet(n)
for n in ['divider','divider_red','desk','phone','console','gauge','reader','printer','chair','chair_blue','plant','paper']:object_tile(n)
for b in (True,False):
 for s in (-1,0,1):scientist(b,s)
for k,v in assets.items():v.save('tiles/'+k+'.png')
# Four rooms on the two axes. Doors are wall slots, furniture occupies a full cell.
rooms=[
('PUNCH OFFICE', ['transom','transom','transom','clock','vent','glass','glass','id1'],['transom','transom','transom','door','transom','transom','transom'],
'''plant 0 0
files 1 0
files 3 0
desk 5 1
chair 5 2
phone_L 1 2
chair_blue_L 2 2
divider_L 3 1
divider_L 3 2
divider_red 5 5
divider_red 6 5
chair_blue 7 5
plant 7 4
reader_L 0 5
cards_L 0 6
paper 3 4''',(3,3)),
('TAPE VAULT',['vent','light','id2','glass','glass','vent','light','vent'],['glass','glass','light','open','glass','glass','vent'],
'''tape 0 0
tape 1 0
cpu 2 0
bank 4 0
bank 5 0
bank 6 0
reader 7 1
files_L 0 5
files_L 0 6
tape_L 2 4
tape_L 2 5
tape_L 2 6
tape_L 5 4
tape_L 5 5
tape_L 5 6
paper 4 2''',(3,2)),
('PERSONNEL',['glass','vent','light','open','id3','glass','glass','clock'],['transom','transom','transom','transom','transom','transom','transom'],
'''files 0 0
files 1 0
cards 5 0
cards 6 0
plant 7 0
desk_L 1 2
chair_L 2 2
divider 0 4
divider 1 4
divider 2 4
files_L 0 6
phone 5 2
chair_blue 5 3
cards 5 5
cards 6 5
paper 2 3''',(3,2)),
('ARITHMETIC',['vent','glass','vent','open','signal1','signal0','signal1','signal2'],['glass','light','glass','open','clock','vent','vent'],
'''cpu 0 0
cpu 1 0
tape 2 0
core 7 1
tape_L 0 1
cpu_L 0 2
gauge 4 2
console 5 2
gauge 6 2
chair 6 3
cpu_L 0 5
tape_L 0 6
printer_L 2 5
bank 6 6
bank 7 6''',(3,3))]
links=[{'E':1,'S':2},{'W':0,'S':3},{'N':0,'E':3},{'N':1,'W':2}]
doors={'E':(7,3),'S':(3,6),'W':(0,3),'N':(3,0)}
def xy(x,y):return 206+(x-y)*25,78+(x+y)*25//2
def paste(n,x,y):
 u,v=xy(x,y);im.alpha_composite(assets[n],(u-25,v-75))
def scaled(name,s=3):
 im.resize((im.width*s,im.height*s),Image.Resampling.NEAREST).save(name+'.png')
def room(k):
 name,topwall,leftwall,things,start=rooms[k]
 furniture=[(int(x),int(y),n) for n,x,y in (l.split() for l in things.splitlines())]
 assert len(set((x,y) for x,y,n in furniture))==len(furniture)
 assert not set(doors[i] for i in links[k]).intersection((x,y) for x,y,n in furniture)
 canvas(440,270,0)
 for y in range(7):
  for x in range(8):
   u,v=xy(x,y)
   if x==7 or y==6:
    for h in range(10,0,-1):im.alpha_composite(assets['floor_slate'],(u-25,v-75+h))
   if k==0:n='ivory' if y!=3 and x!=3 else 'petrol'
   if k==2:n='mist' if x%3 or y%2 else 'cold'
   if k==1:n='mist' if x not in [1,6] else 'cold'
   if k==3:n='cold' if y!=3 and x!=3 else 'rust'
   paste('floor_'+n,x,y)
 for e in links[k]:
  x,y=doors[e];u,v=xy(x,y)
  if e in 'ES':
   for j in range(1,4):
    a,b=xy(x+j*(e=='E'),y+j*(e=='S'))
    im.alpha_composite(assets['floor_slate'],(a-25,b-75))
   sign=1 if e=='E' else -1
   for j in (0,1):
    line(u+sign*7,v+4+j,u-sign*5,v+4+j,14)
    line(u+sign*7,v+4+j,u+sign*7,v-3+j,14)
    line(u+sign*7,v+4+j,u-sign*5,v-3+j,14)
 for i,n in enumerate(topwall):paste('wall_'+n,i,0)
 for j,n in enumerate(leftwall):paste('wall_'+n+'_L',0,j)
 if k==3:
  for z in (0,4):
   for a,b in [((355,175),(302,149)),((302,149),(348,126))]:line(a[0],a[1]+z,b[0],b[1]+z,1)
  for i in range(6):line(323+i*4,152+i*2,326+i*4,150+i*2,23)
 # Ambient occlusion painted in a single pool under each object
 for x,y,n in furniture:
  if n=='paper':continue
  u,v=xy(x,y)
  if n.startswith('divider'):
   for i in range(23):
    r=i-22 if n.endswith('_L') else 22-i
    line(u+r,v-i//2,u+r-2,v-i//2+1,5)
   continue
  for j in range(-7,10):
   r=round(19-abs(j-1)*1.6)
   for i in range(-r,r):
    p=(u+i,v+j)
    if p[1]<270:im.putpixel(p,blend(im.getpixel(p),1,.32 if abs(i)<r-2 else .19))
 def tone(scene):
  pix=scene.load()
  for y in range(scene.height):
   for x in range(scene.width):
    c=pix[x,y]
    if c[:3]==P[0]:continue
    u,v=x,y
    shade=[.12,.32,.17,.42][k]+.21*min(1,((x-198)/189)**2+((y-113)/120)**2)
    if c[:3] in (P[23],P[15],P[20],P[37],P[31]):shade=.06
    c=blend(c,25 if k==1 else 1,shade)
    if k==3:c=blend(c,18,max(0,.30-math.hypot(x-309,y-81)/294))
    pix[x,y]=c+(255,)
 tone(im)
 im.save('room%d.png'%k)
 floorimg=im.copy()
 for x,y,n in sorted(furniture+[(*start,'front1')],key=lambda a:a[0]+a[1]):
  paste(n,x,y)
 for y in range(270):
  for x in range(440):
   c=im.getpixel((x,y))
   if c!=floorimg.getpixel((x,y)) and c[:3] not in [P[i] for i in (23,20,37,15)]:
    im.putpixel((x,y),blend(c,1,[.09,.22,.12,.29][k]))
 # Pools of light, a stepped falloff and warm telltales.
 glows=[[(99,91,42,22),(244,107,47,23),(177,37,43,29)],[(62,96,62,29),(214,57,53,28)],[(87,95,62,23),(220,61,53,29)],[(283,93,45,20),(227,114,43,35),(92,63,40,27)]][k]
 for y in range(270):
  for x in range(440):
   c=im.getpixel((x,y))
   if c[:3]==P[0]:continue
   for u,v,r,co in glows:
    a=max(0,1-math.hypot(x-u*1.25,y-v*1.25)/(r*1.25))
    if a:c=blend(c,co,int(22*a*a)/64)
   im.putpixel((x,y),c)
 text(10,11,'M R L',21);text(10,20,'1958',6)
 text(430-len(name)*4,11,name,12);text(422,20,'0'+str(k+1),21)
 scaled('view%d'%k)
 return dict(name=name,objects=furniture,start=start,links=links[k])
data=list(map(room,range(4)))
json.dump(data,open('plan.json','w'),indent=1)

def kit():
 canvas(504,471,0)
 text(12,10,'CARBON COPY',14,2);text(372,11,'MERIDIAN RESEARCH LABORATORIES',11)
 text(13,26,'1958  /  UNIT CATALOGUE',21)
 text(372,23,'1 X 1  /  50 X 25 PX',7)
 rows=[('01   /   ARCHITECTURE', ['wall_door','wall_locked','wall_glass','wall_vent','wall_clock','wall_id1','divider','divider_red'],['DOOR','INTERLOCK','GLASS','LOUVRE','CLOCK','SECTOR','SCREEN','SCREEN B']),
 ('02   /   DATA PROCESSING',['tape','cpu','core','bank','cards','files','reader','printer'],['TAPE','LOGIC','CONTROL','STORAGE','INDEX','FILES','READER','PRINTER']),
 ('03   /   OFFICES',['desk','phone','console','chair','chair_blue','plant','front1','back1'],['DESK','TELEPHONE','SCOPE','CHAIR','CHAIR B','PLANT','DR VALE','REVERSE']),
 ('04   /   CONTROL ROOM', ['wall_transom','wall_signal0','wall_signal1','wall_signal2','gauge','console','gauge','core'],['TRANSOM','LINE A','LINE B','LINE C','METERS','CONTROL','METERS','BEACON'])]
 for j,(title,mods,names) in enumerate(rows):
  y=[40,150,241,326][j];rect(12,y,480,1,4);text(12,y+5,title,13)
  base=[125,216,301,411][j]
  for i,n in enumerate(mods):
   x=42+i*60
   im.alpha_composite(assets['floor_slate'],(x-25,base-75))
   im.alpha_composite(assets[n],(x-25,base-75))
   text(x-len(names[i])*2,base+15,names[i],7)
 rect(12,436,480,1,4)
 for i,n in enumerate(['ivory','mist','cold','petrol','rust','slate']):
  im.alpha_composite(assets['floor_'+n],(15+50*i,453-75))
 for j,c in enumerate([0,2,4,6,7,12,13,14,17,19,20,26,27,29,34,37]):
  rect(333+j%8*20,442+j//8*12,19,11,c)
 scaled('catalogue',3)
kit()
