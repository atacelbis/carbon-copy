"""Pixel animation strips. Every cell shares the still kit's foot anchor."""
from PIL import Image
import math
import art as a
from art import canvas, rect, dot, line, oval, face, text, head

def base(name):
 canvas()
 a.im.alpha_composite(a.assets[name])

def staff(role):
 canvas()
 coat,edge,skin={'operator':(35,33,46),'clerk':(27,26,45),'technician':(57,56,43)}[role]
 for x in (21,27):
  rect(x,76,3,15,skin if role=='operator' else 2)
  rect(x,91,4,2,0)
 rect(22,54,7,5,skin)
 rect(20,58,10,20,coat)
 for x in (18,29):
  rect(x,59,3,15,edge);rect(x,74,3,3,skin)
 rect(19,58,12,8,coat)
 rect(20,64,2,13,edge)
 rect(21,57,8,2,13)
 if role=='operator':
  rect(20,68,10,13,edge);rect(19,72,12,10,coat)
  rect(18,78,14,5,coat);rect(18,82,14,1,edge)
  rect(20,68,10,2,2);rect(25,68,2,2,23)
  rect(23,59,4,2,14);dot(25,61,14)
 elif role=='technician':
  rect(19,59,12,5,coat);rect(18,69,3,2,12);rect(29,69,3,2,12)
  rect(20,75,11,3,edge)
  rect(23,59,4,2,2);rect(24,60,2,3,2);rect(27,63,3,4,14)
  rect(28,61,1,4,18)
 else:
  rect(23,58,4,12,14);rect(24,59,2,8,19)
  rect(19,66,13,10,56);rect(20,65,5,2,58);rect(20,67,12,8,58)
  rect(21,68,6,2,14);rect(18,73,12,3,edge);rect(27,73,4,3,skin)
 head(style=role)
 return a.im.copy()

def walk(i,back=False):
 canvas()
 # Contact, passing and raised heel. Swap the opposed limbs at half-cycle.
 stride=[0,2,4,3,0,-2,-4,-3][i]
 rise=[0,1,1,0,0,1,1,0][i]
 for side in (-1,1):
  x=22 if side<0 else 28
  dx=side*stride
  lift=[0,0,0,2,3,2,0,0][(i+(4 if side<0 else 0))%8]
  knee=x+dx//2+int(lift>0)
  sole=x+dx
  for p in (-1,0,1):
   line(x+p,76-rise,knee+p,84-lift,2)
   line(knee+p,84-lift,sole+p,91-lift,1)
  rect(sole-1,91-lift,4,2,0)
 still=a.assets['back1' if back else 'front1']
 a.im.alpha_composite(still.crop((16,41,34,79)),(16,41-rise))
 for side in (-1,1):
  x=19 if side==-1 else 30
  dx=-side*stride
  y=73-rise-abs(dx)//2
  rect(x-1,63-rise,3,15,(0,0,0,0))
  for j in (-1,0,1):
   line(x+j,61-rise,x+dx+j,y,7 if j==-1 else 12)
  rect(x+dx-1,y,3,3,45)
 return a.im.copy()

def cup(i):
 base('front1')
 x,y=[(34,68),(35,65),(34,61),(32,58),(30,55),(30,55),(32,58),(34,63)][i]
 rect(29,69,3,9,(0,0,0,0))
 for j in (-1,0,1):
  line(30+j,65,33+j,70,12)
  line(33+j,70,x+j,y+4,13)
 rect(x+2,y+3,3,3,45)
 rect(x+3,y+1,3,3,14);dot(x+4,y+2,5)
 rect(x-1,y,5,6,14);rect(x-1,y+1,1,5,7)
 rect(x,y,4,1,40);rect(x,y+4,4,1,19)
 if i<4 or i>5:
  for j in range(4):
   dot(x+2+int((i+j)%4<2),y-2-j-i%2,7)
 else:
  rect(25,50,2,1,42);rect(29,50,2,1,42)
 return a.im.copy()

def punch(i):
 base('reader')
 # A blank feeds from the hopper. Punches advance across the card in pairs.
 width=[0,3,6,9,12,14,14,14][i]
 if width:
  face(5,14,26,width,9,14)
  face(5,14,26,width,1,20)
  for j in range(max(0,width-2)):
   if j%3!=2:face(6+j,14,24-((j*7)%5),1,2,1)
  face(5,14,18,width,1,11)
 if 1<=i<=5:face(4+2*i,15,27,3,2,19)
 if i in (2,4,6):face(21,13,27,2,2,38)
 return a.im.copy()

def door(i):
 base('wall_open')
 # Track follows the plane of the wall, clipping the sliding leaf at the jamb.
 shift=[0,2,5,8,12,15,18,20][i]
 for col in range(20-shift):
  sx=26+col
  y=21+(col+5+a.PHASE)//2
  strip=a.assets['wall_door'].crop((sx,y,sx+1,y+60))
  a.im.alpha_composite(strip,(sx+shift,21+(col+5+shift+a.PHASE)//2))
 return a.im.copy()

def tape(i):
 base('tape')
 for j,x in enumerate((3,12)):
  u,v=a.origin(x,17,49)
  oval(u,v,9,10,13);oval(u+1,v+1,7,8,5);oval(u+3,v+3,3,4,1)
  for spoke in range(3):
   angle=math.tau*(spoke/3+i/24+j/8)
   dx=round(3*math.sin(angle));dy=round(3*math.cos(angle))
   rect(u+3+dx,v+4+dy,2,2,14)
  rect(u+4,v+4,1,2,12)
 face(18,17,23,2,2,38 if i<6 else 35)
 return a.im.copy()

def printer(i):
 base('printer')
 face(6,14,24,13,12,14)
 for j in range(11):
  if (j-i)%2==0:face(8,14,24-j,5+((j-i)//2)%4,1,5)
  if j%4==i%4:face(6,14,24-j,1,1,6)
 return a.im.copy()

roles=['operator','technician','clerk']
crew=[staff(role) for role in roles]
for role,sprite in zip(roles,crew):
 sprite.save('tiles/'+role+'.png')
tracks={'walk':walk,'away':lambda i:walk(i,True),'punch':punch,
        'coffee':cup,'door':door,'tape':tape,'printer':printer}
frames={name:[draw(i) for i in range(8)] for name,draw in tracks.items()}
sheet=Image.new('RGBA',(400,len(frames)*108))
for row,strip in enumerate(frames.values()):
 for i,frame in enumerate(strip):
  assert frame.getbbox() and frame.getbbox()[3]<=108
  sheet.alpha_composite(frame,(50*i,108*row))
sheet.save('motion.png')

def staff_sheet():
 canvas(300,132,0)
 text(10,10,'MERIDIAN',14,2);text(194,12,'PERSONNEL   /   1958',7)
 rect(10,28,280,1,4)
 for i,(title,sprite) in enumerate(zip(['DR VALE','KEYPUNCH','TECHNICIAN','RECORDS'],[a.assets['front1']]+crew)):
  x=42+i*72
  rect(x-30,36,60,70,[7,12,29,11][i])
  rect(x-30,94,60,12,[28,35,27,5][i]);oval(x-10,96,20,4,3)
  a.im.alpha_composite(sprite,(x-25,5))
  text(x-30,112,'0'+str(i+1),20);text(x-18,112,title,13)
 a.scaled('staff',4)
staff_sheet()

def study(t):
 canvas(324,275,0)
 text(10,9,'CARBON COPY',14,2);text(212,12,'MOTION STUDIES  /  04',7)
 rect(10,26,304,1,4)
 for j,(name,label) in enumerate([('walk','WALK'),('punch','KEYPUNCH'),('coffee','COFFEE'),
                                 ('door','INTERLOCK'),('tape','TAPE'),('printer','PRINTER')]):
  x=58+j%3*104;y=120+j//3*122
  rect(x-48,y-89,96,102,[7,11,29,11,7,29][j])
  rect(x-48,y-19,96,32,35 if j%2==0 else 27)
  for k in range(-5,3):
   offset=t*3%24 if not j else 0
   for u in range(48):
    px=k*24-offset+u
    if -48<=px<48:dot(x+px,y+12-u//2,34 if j%2==0 else 26)
  oval(x-16,y-4,32,9,33 if j%2==0 else 25)
  n=t%8
  if name=='coffee':n=[0,0,1,2,3,4,4,5,5,6,7,0,0,0,0,0][t%16]
  if name=='door':n=min(7,t%16,15-t%16)
  if name=='punch':n=min(7,t%16)
  if name=='printer':n=t//2%8
  if name=='punch':
   oval(x-26,y-11,21,5,25)
   a.im.alpha_composite(crew[0],(x-40,y-102))
   reach=int(t<7 and t%2==0)*2
   rect(x-24,y-31,3,6,35);rect(x-24,y-29,3,4,35)
   for z in range(3):
    line(x-23,y-33+z,x-7,y-29+reach+z,33)
   rect(x-8,y-29+reach,4,3,46)
   rect(x-8,y-36,6,3,35);rect(x-4,y-36,3,3,46)
  a.im.alpha_composite(frames[name][n],(x-25+(8 if name=='punch' else 0)-(10 if name=='door' else 0),y-93))
  text(x-48,y+19,'0'+str(j+1),20);text(x-34,y+19,label,13)
 return a.im.convert('RGB').resize((972,825),Image.Resampling.NEAREST)
loop=[study(i) for i in range(16)]
loop[0].save('motion.gif',save_all=True,append_images=loop[1:],duration=120,loop=0,disposal=2)
