"""CARBON COPY   |   Native pixel drawings, one diamond per module."""
from PIL import Image, ImageDraw
import math, json, os
from pathlib import Path
os.chdir(Path(__file__).parent)
# Midnight ink, dove grey, warm bone, enamel, petrol glass and walnut.
pal="""1d2635 232e41 344053 485469 636d7b 8b9097 aaa9a5 bfb8aa
414955 676e7f 9b9188 bfb9ad d9ceba eee3cc f5f1d9 fffbe8
733e42 974043 b64242 d9564e ed7465 f7957c eeb982 f6dc9a
30394a 344863 4a6481 66829c 8fa7be b1becc d6dce5 e6e7e8
203c40 315951 417566 518573 629681 89b49a caf1be fffbe8
513736 77483c 976251 bf8866 d6ae81 efc599 f2ce9f f4ead3
afa698 677894 d5cec1 777f8a 95aca9 364e56 608671 385e67
bc8a46 dca35a f2c87a 8c6552 cda175 455765 668794 aec5c5""".split()
P=[tuple(bytes.fromhex(x)) for x in pal]
def color(c):return P[c] if isinstance(c,int) else c
def canvas(w=50,h=108,bg=None):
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
def origin(x,y,h):return 25+x-y,81+(x+y)//2-h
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
# Upright dimensions are measured on the face, before projection.
WALL, DOOR, MACHINE, SCREEN = 25, 20, 20, 12
def panel_height(width):
 return width*3

def floor():
 for n,c in [('ivory',12),('mist',7),('petrol',26),('rust',16),('slate',4),('cold',5)]:
  canvas()
  for x in range(50):
   r=max(24-x,x-25)
   y=81+r//2
   rect(x,y,1,94+(24-r)//2-y,c)
   if n in ('mist','cold','ivory'):dot(x,y,11 if n=='ivory' else (6 if n=='mist' else 51))
   if n in ('petrol','rust'):
    if x%6==2:dot(x,y,49 if n=='petrol' else 41)
    for j in range(y+3,94+(24-r)//2,4):
     if (x*3+j)%17==0:dot(x,j,49 if n=='petrol' else 41)
  put('floor_'+n)

def wall(n):
 canvas()
 def f(x,z,w,h,c):face(x,2,z,w,h,c)
 h=panel_height(WALL)
 block(0,0,0,WALL,2,h,6,12,3)
 f(0,h,1,h,5)
 f(0,h,WALL,3,3)
 f(0,4,WALL,4,2)
 f(1,72,24,4,7);f(1,68,24,2,11)
 f(1,66,1,60,13);f(1,6,24,2,11)
 if n in ('glass','transom'):
  sill=24 if n=='glass' else 54
  f(0,72,25,72-sill,1)
  f(2,70,23,68-sill,25)
  f(2,69,23,2,28)
  f(2,66,23,4,26)
  if n=='glass':
   for i in range(2,25):f(i,50-i//2,1,4,26)
   f(12,71,1,45,1)
  else:
   f(2,52,23,48,13);f(2,52,23,4,11);f(2,48,2,44,12);f(2,6,23,2,12)
 if n in ('door','locked','open'):
  z=panel_height(DOOR)
  f(1,z+2,24,z+2,1)
  if n=='open':
   f(3,z,DOOR,z,0);f(3,2,DOOR,2,38)
  else:
   f(3,z,DOOR,z,33);f(5,52,16,19,1);f(6,51,14,17,25)
   f(3,z,20,3,32);f(3,57,1,54,35);f(5,33,16,1,35);f(6,50,14,3,27);f(5,26,2,9,2);f(5,25,5,2,14)
  f(6,69,14,5,2);f(7,68,12,3,20 if n=='locked' else 38)
 if n=='vent':
  f(4,63,17,12,6)
  for i in range(4):f(5,61-2*i,15,1,2)
  f(8,41,10,13,14);f(8,41,10,3,19);f(10,35,6,1,5);f(10,32,4,1,5)
 if n=='clock':
  oval(28,29,14,17,1);oval(29,30,12,15,14)
  line(35,37,35,32,1);line(35,37,39,39,1);dot(35,37,19)
 if n.startswith('id'):
  f(0,72,25,68,19);f(0,72,25,4,18);f(1,68,1,62,20);f(0,6,25,2,18)
  for i in range(5,20):
   for j,row in enumerate(glyph[abc.index(n[-1])]):
    if int(row)&(4>>((i-5)//5)):f(i,60-j*6,1,6,14)
  f(6,19,13,1,14);f(6,16,7,1,14)
 if n=='light':
  f(1,72,24,68,7)
  block(1,2,59,23,2,6,5,2,3);face(2,4,64,21,3,15)
 if n.startswith('signal'):
  j=int(n[-1])
  f(0,72,25,68,1);f(1,71,24,65,2)
  rail=[19,36,29][j]
  for z in (40,56):f(0,z,25,1,rail)
  for i in [4,19]:
   f(i,56,1,17,rail)
   for t in range(3):f(i,53-t*5,1,2,15 if (i+t+j)%3==0 else 20)
  f(4,47,8,1,rail);f(11,47,1,7,rail)
  f(0,34,25,1,6);f(4,28,17,6,1)
  for i in range(6):f(5+3*i,26,1,2,[20,6,38,5][(i+j)%4])
  if j==1:
   f(6,67,14,6,0)
   for i in range(4):f(7+i*3,66,2,1,20);f(8+i*3,65,1,3,19)
  else:f(4,65,7,1,7)
 # Narrow exposed edge of the suspended fluorescent grid.
 block(0,0,h-1,25,6,1,4,2,2)
 top(1,1,h,23,4,15 if n not in ('vent','glass','door','id1','id2','id3') else 7)
 put('wall_'+n,True)

def cabinet(n):
 canvas()
 def f(x,z,w,h,c):face(x,17,z,w,h,c)
 h=panel_height(MACHINE)
 enamel=n in ('tape','core','cpu')
 block(2,3,0,MACHINE,14,h,13,19 if enamel else 12,18 if enamel else 5)
 # Recessed kick plate, rolled enamel edge and narrow side return.
 f(2,57,1,51,20 if enamel else 14)
 f(2,6,20,2,18 if enamel else 7)
 face(22,3,54,2,50,17 if enamel else 4,True)
 face(22,5,54,12,2,17 if enamel else 4,True)
 face(22,6,50,1,39,19 if enamel else 6,True)
 f(2,4,20,4,1);face(22,3,4,14,4,1,True)
 f(2,60,20,6,13);f(4,58,6,2,2)
 face(22,3,60,14,6,7,True)
 f(19,58,1,2,19);f(2,55,20,1,7);top(3,4,60,18,1,14)
 if n=='tape':
  f(2,54,20,29,1);f(3,53,18,26,2)
  for x in (3,12):
   u,v=origin(x,17,49)
   oval(u,v,9,10,13);oval(u+2,v+2,5,6,2);rect(u+4,v+4,2,2,13)
   dot(u+4,v+1,2);dot(u+6,v+7,2);dot(u+1,v+6,2)
   f(x+1,39,1,9,7);f(x+7,40,1,9,7)
  f(4,31,15,1,7);f(4,23,12,2,1);f(18,23,2,2,38)
  f(6,38,12,4,1);f(7,37,4,1,6);f(14,37,3,1,6)
  f(5,15,1,7,18);f(6,15,1,7,20)
 elif n in ('cpu','core'):
  f(2,54,20,16,1)
  for j in range(3):
   for i in range(6):
    f(4+i*3,51-j*4,1,2,[38,4,4,20,14][(i+j*i+2*j)%5])
  f(3,36,11,2,14);f(19,36,1,5,1)
  if n=='core':
   block(8,6,60,8,6,2,5,2,1)
   oval(23,21,8,9,19);rect(24,23,6,5,20);rect(25,23,4,3,21)
  else:
   for j in range(3):f(5,14-j*2,13,1,18)
 elif n=='cards':
  for j in range(6):
   for i in range(2):
    x=3+i*9;z=53-j*8
    f(x,z,8,7,5);f(x+2,z-1,4,2,14);f(x+2,z-4,4,1,1)
 elif n=='files':
  for j in range(4):
   z=53-j*12;f(3,z,18,11,3);f(8,z-2,8,2,13);f(8,z-6,8,2,1)
 elif n=='bank':
  for j in range(3):
   z=53-j*16;f(2,z,20,14,26);f(4,z-3,16,3,1);f(16,z-9,3,2,20)
 put(n,True)
def object_tile(n):
 canvas()
 if n.startswith('divider'):
  h=panel_height(SCREEN)
  block(0,1,0,25,2,h,6,2,1)
  for x in (0,12):
   face(x,3,h-1,11,h-3,27 if n=='divider' else 19)
   face(x,3,h-1,11,9,29)
   face(x,3,h-10,11,2,26 if n=='divider' else 18)
   face(x,3,h-12,1,21,28 if n=='divider' else 20)
   face(x,3,4,11,2,26 if n=='divider' else 18)
  for x in [1,23]:block(x,0,0,1,5,2,5,3,2)
 if n in ('desk','phone','reader','printer'):
  for x in [3,21]:
   for y in [4,15]:deskleg(x,y,14)
  block(1,2,13,23,15,2,12,6,5);top(2,15,15,21,1,13)
  block(2,3,4,8,13,9,9,5,8);face(3,16,10,6,1,11);face(2,16,8,8,1,41)
  if n=='phone':
   block(4,5,15,9,8,4,20,18,17);oval(21,68,7,4,1);oval(23,69,3,2,13)
   block(3,5,19,11,3,2,19,18,17)
   for x in (3,12):block(x,5,18,2,4,3,20,18,17)
   top(14,7,15,7,8,14);top(15,10,15,4,1,9);top(15,12,15,3,1,9)
  if n=='desk':
   top(5,8,15,9,7,14);top(6,9,15,6,1,9);top(6,11,15,4,1,10)
   block(15,7,15,6,8,4,4,2,1);top(16,10,19,4,3,6);face(16,15,18,4,1,14)
   face(15,8,25,6,6,14);face(16,8,22,4,1,10)
   block(4,4,15,2,2,10,6,3,1);block(1,3,25,10,5,3,35,33,32);face(2,8,25,8,1,23)
   # A diner cup at the near corner.
   oval(15,74,7,3,5);rect(16,70,4,6,14);rect(15,71,2,3,13)
   rect(16,71,1,4,7);rect(17,70,3,1,41)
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
  top(6,8,10,12,2,a[1]);top(6,16,10,12,1,21 if n=='chair' else 29)
  face(6,7,20,12,1,a[0]);face(6,7,11,12,1,a[2])
 if n=='plant':
  # Rubber tree in a tapered ceramic pot on a low walnut stand.
  rect(19,86,2,7,40);rect(29,86,2,7,40)
  oval(17,84,16,6,41);oval(18,82,14,6,10)
  for j in range(10):
   u=j//5
   rect(17+u,75+j,16-2*u,1,12)
   rect(17+u,75+j,4-u,1,14);rect(29,75+j,4-u,1,10)
  oval(16,71,18,8,14);oval(18,72,14,5,40)
  line(24,75,24,52,41);line(25,75,27,44,42)
  for x,y,side,lit in [(26,48,1,0),(25,54,-1,1),(26,59,1,1),(24,65,-1,0),(25,70,1,0)]:
   line(x,y,x+4*side,y-4,33)
   for i,r in enumerate((1,2,3,3,3,3,3,2,2,1)):
    u=x+(3+i)*side;v=y-4-i//3
    rect(u,v-r,1,r,35+lit);rect(u,v,1,r+1,32+lit)
    if 2<i<8:dot(u,v-1,36 if lit else 34)
 if n=='paper':
  top(6,7,0,12,9,14);top(7,11,0,8,1,9);top(7,9,0,6,1,19);top(7,13,0,5,1,10)
 put(n,True)
def scientist(back,step):
 canvas()
 # Keep the shoulders and feet fixed while lengthening the head.
 for x,dx in [(21,step),(27,-step)]:
  rect(x,76,3,10,1);rect(x+dx*2,85,3,8,1);rect(x,80,1,5,2)
  rect(x+dx*2,91-abs(dx)*(dx<0)*2,4,2,0)
 rect(21,54,8,5,43)
 rect(20,57,10,2,14)
 rect(19,59,12,13,14)
 for x,direction in [(18,step),(29,-step)]:
  rect(x,60,3,14+direction,12);rect(x,61,1,11,7)
  rect(x,74+direction,3,3,45)
 rect(21,61,8,18,14)
 rect(21,64,1,15,7);rect(21,77,8,2,12);rect(28,65,1,11,13)
 if back:
  rect(21,58,8,1,12)
  rect(21,69,8,1,7)
  rect(25,74,1,5,12)
 else:
  rect(24,57,2,13,19)
  rect(26,63,3,4,26);rect(26,64,3,1,15)
  rect(22,72,3,1,7);rect(26,72,3,1,7)
 head(back)
 put(('back' if back else 'front')+str(step+1),True)

def head(back=False,style='vale'):
 # Eyes occupy exactly one native pixel each. All profiles face slightly right.
 skin,shade,hair={'vale':(45,43,1),'operator':(46,43,40),
                  'technician':(43,42,0),'clerk':(45,43,6)}[style]
 if style=='operator':oval(16,42,7,8,hair)
 if style=='clerk':oval(18,43,13,10,hair)
 if back:
  rect(22,42,8,1,hair)
  rect(20,45,11,9,hair);rect(21,43,9,12,hair)
  rect(20,46,11,6,hair);rect(21,54,9,2,shade)
 else:
  rect(21,45,10,10,skin);rect(23,54,7,2,skin)
  rect(21,48,2,6,shade);rect(19,50,3,3,skin)
  rect(23,55,6,1,shade)
  rect(20,45,3,5,hair);rect(20,43,11,3,hair);rect(22,42,8,1,hair)
  rect(20,44,5,3,hair);rect(23,46,1,2,hair)
  if style=='operator':
   rect(18,46,3,8,hair);rect(24,45,7,2,hair);dot(21,53,14)
  if style=='technician':
   rect(20,44,12,3,hair);rect(24,52,6,1,hair)
  if style=='clerk':rect(24,44,8,2,hair);rect(19,46,2,6,hair)
  dot(25,50,0);dot(29,50,0)
 rect(22,43,5,1,{'vale':4,'operator':41,'technician':2,'clerk':12}[style])

def lift_car():
 # One 25 by 25 bay. The two near walls and the ceiling are cut away.
 canvas()
 top(0,0,0,25,25,56);top(1,1,0,23,23,40);top(2,2,0,21,21,17)
 for i in range(4,22,3):top(i,3,0,1,19,16)
 for side in (True,False):
  def panel(u,z,w,h,c):
   face(0 if side else u,u if side else 0,z,w,h,c,side)
  panel(0,75,25,75,40 if side else 41)
  for i in range(1,24,4):
   panel(i,65,3,60,41 if side else 42);panel(i,65,1,60,42 if side else 43)
  for z,h,c in [(75,2,58),(73,1,56),(72,5,13),(68,2,56),(66,2,40),
                (28,4,40),(29,1,58),(28,1,56),(6,6,1),(6,1,56)]:
   panel(0,z,25,h,c)
  panel(1,71,23,3,15)
  panel(23,75,2,75,56);panel(23,74,1,73,58)
  panel(0,66,1,65,40)
 # Brushed selector plate and a bakelite intercom with a brass grille.
 face(13,0,54,8,23,56);face(14,0,53,6,21,1)
 for i in range(5):
  for j in range(2):face(15+j*3,0,48-3*i,1,1,23 if i==2 and j==0 else 7)
 face(15,0,51,4,1,19)
 face(0,13,48,7,12,40,True);face(0,14,47,5,10,56,True)
 for z in (45,43,41):face(0,15,z,3,1,40,True)
 face(0,16,39,1,1,20,True)
 put('cab')

floor()
lift_car()
for n in ['transom','signal0','signal1','signal2','plaster','glass','door','locked','open','clock','vent','id1','id2','id3','light']:wall(n)
for n in ['tape','cpu','core','cards','bank','files']:cabinet(n)
for n in ['divider','divider_red','desk','phone','console','gauge','reader','printer','chair','chair_blue','plant','paper']:object_tile(n)
for b in (True,False):
 for s in (-1,0,1):scientist(b,s)
for k,v in assets.items():v.save('tiles/'+k+'.png')
# Four rooms on the two axes. Doors are wall slots, furniture occupies a full cell.
rooms=[
('PUNCH OFFICE', ['transom','transom','transom','clock','vent','glass','glass','id1'],['transom','transom','transom','locked','transom','transom','transom'],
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
paper 4 2''',(2,2)),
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
cards 6 5
cards 7 5
paper 3 3''',(3,2)),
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
def xy(x,y):return 206+(x-y)*25,96+(x+y)*25//2
def paste(n,x,y):
 u,v=xy(x,y);im.alpha_composite(assets[n],(u-25,v-93))
def scaled(name,s=3):
 im.resize((im.width*s,im.height*s),Image.Resampling.NEAREST).save(name+'.png')
def room(k):
 name,topwall,leftwall,things,start=rooms[k]
 furniture=[(int(x),int(y),n) for n,x,y in (l.split() for l in things.splitlines())]
 assert len(set((x,y) for x,y,n in furniture))==len(furniture)
 assert not set(doors[i] for i in links[k]).intersection((x,y) for x,y,n in furniture)
 canvas(440,288,0)
 for y in range(7):
  for x in range(8):
   u,v=xy(x,y)
   if x==7 or y==6:
    im.paste(P[1],(u-25,v-83,u+25,v+25),assets['floor_slate'])
   n=['petrol','cold','ivory','slate'][k]
   if k==3:im.paste(P[26],(u-25,v-93,u+25,v+15),assets['floor_slate'])
   else:paste('floor_'+n,x,y)
 for e in links[k]:
  x,y=doors[e];u,v=xy(x,y)
  if e in 'ES':
   for j in range(1,4):
    a,b=xy(x+j*(e=='E'),y+j*(e=='S'))
    im.alpha_composite(assets['floor_slate'],(a-25,b-93))
   sign=1 if e=='E' else -1
   ink=1 if k==2 else 15
   for j in (0,1):
    line(u+sign*7,v+4+j,u-sign*5,v+4+j,ink)
    line(u+sign*7,v+4+j,u+sign*7,v-3+j,ink)
    line(u+sign*7,v+4+j,u-sign*5,v-3+j,ink)
 for i,n in enumerate(topwall):paste('wall_'+n,i,0)
 for j,n in enumerate(leftwall):paste('wall_'+n+'_L',0,j)
 if k==3:
  for z in (0,4):
   for a,b in [((355,175),(302,149)),((302,149),(348,126))]:line(a[0],a[1]+z+18,b[0],b[1]+z+18,1)
  for i in range(6):line(323+i*4,170+i*2,326+i*4,168+i*2,23)
 # Slim contact at the skirting, in the floor's own shadow tone.
 for side,wallrow in enumerate((topwall,leftwall)):
  for i,panel in enumerate(wallrow):
   if panel=='open':continue
   u,v=xy(0,i) if side else xy(i,0)
   for j in range(24):
    rect(u+(j-2 if not side else 1-j),v-10+j//2,1,2,[33,51,11,1][k])
 # One solid contact shadow per unit. Overlaps never accumulate.
 for x,y,n in furniture:
  if n=='paper':continue
  u,v=xy(x,y)
  if n.startswith('divider'):
   for i in range(23):
    r=i-22 if n.endswith('_L') else 22-i
    line(u+r,v-i//2,u+r-2,v-i//2+1,3)
   continue
  for j in range(-8,10):
   r=17-abs(j-1)*2
   if r>0:rect(u-r-3,v+j,2*r,1,[33,4,6,1][k])
 im.save('room%d.png'%k)
 for direction in ('N','W'):
  if direction in links[k]:
   paste('wall_door_L' if direction=='W' else 'wall_door',*doors[direction])
 u,v=xy(*start)
 rect(u-9,v-1,18,3,2);rect(u-6,v-2,12,5,2)
 for x,y,n in sorted(furniture+[(*start,'front1')],key=lambda a:a[0]+a[1]):
  paste(n,x,y)
 text(10,11,'M R L',21);text(10,20,'1958',6)
 text(430-len(name)*4,11,name,12);text(422,20,'0'+str(k+1),21)
 scaled('view%d'%k)
 return dict(name=name,objects=furniture,start=start,links=links[k])
data=list(map(room,range(4)))
json.dump(data,open('plan.json','w'),indent=1)

def kit():
 canvas(504,550,0)
 text(12,10,'CARBON COPY',14,2);text(372,11,'MERIDIAN RESEARCH LABORATORIES',11)
 text(13,26,'1958  /  UNIT CATALOGUE',21)
 text(372,23,'1:3 PANELS / 50 X 25 PX',7)
 rows=[('01   /   ARCHITECTURE', ['wall_door','wall_locked','wall_glass','wall_vent','wall_clock','wall_id1','divider','divider_red'],['DOOR','INTERLOCK','GLASS','LOUVRE','CLOCK','SECTOR','SCREEN','SCREEN B']),
 ('02   /   DATA PROCESSING',['tape','cpu','core','bank','cards','files','reader','printer'],['TAPE','LOGIC','CONTROL','STORAGE','INDEX','FILES','READER','PRINTER']),
 ('03   /   OFFICES',['desk','phone','console','chair','chair_blue','plant','front1','back1'],['DESK','TELEPHONE','SCOPE','CHAIR','CHAIR B','PLANT','DR VALE','REVERSE']),
 ('04   /   CONTROL ROOM', ['wall_transom','wall_signal0','wall_signal1','wall_signal2','gauge','console','gauge','core'],['TRANSOM','LINE A','LINE B','LINE C','METERS','CONTROL','METERS','BEACON'])]
 for j,(title,mods,names) in enumerate(rows):
  y=[40,170,280,380][j];rect(12,y,480,1,4);text(12,y+5,title,13)
  base=[145,255,355,490][j]
  for i,n in enumerate(mods):
   x=42+i*60
   im.alpha_composite(assets['floor_slate'],(x-25,base-93))
   im.alpha_composite(assets[n],(x-25,base-93))
   text(x-len(names[i])*2,base+15,names[i],7)
 rect(12,515,480,1,4)
 for i,n in enumerate(['ivory','mist','cold','petrol','rust','slate']):
  im.alpha_composite(assets['floor_'+n],(15+50*i,532-93))
 for j,c in enumerate([0,2,4,6,7,12,13,14,17,19,20,26,27,29,34,37]):
  rect(333+j%8*20,521+j//8*12,19,11,c)
 scaled('catalogue',3)
kit()

def proportion_sheet():
 # Independent of the level layout, so faces can be compared on one baseline.
 canvas(345,167,0)
 text(11,9,'CARBON COPY',14,2)
 text(11,25,'MRL  /  PANEL STUDY   04',20)
 text(235,11,'UPRIGHTS   /   1:3',13)
 text(235,23,'50 X 25 FLOOR',7)
 rect(11,36,323,1,4)
 samples=[('wall_door','DOOR','20 X 60'),('tape','TAPE','20 X 60'),('front1','VALE','14 X 51'),
          ('back1','REVERSE','14 X 51'),('divider_red','SCREEN X2','12 X 36'),('wall_signal0','SIGNAL','25 X 75')]
 for i,(sprite,label,size) in enumerate(samples):
  x=37+i*54
  im.alpha_composite(assets['floor_petrol'],(x-25,37))
  im.alpha_composite(assets[sprite],(x-25,37))
  text(x-2*len(label),147,label,14)
  text(x-2*len(size),156,size,7)
 scaled('proportions',4)
proportion_sheet()
