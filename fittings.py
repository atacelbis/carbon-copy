"""Plaza furnishing kit. Units, including the entire lift, fit one grid cell."""
import math
from PIL import Image
import art as a
from art import canvas, face, top, block, oval, dot, line, rect, origin

def wall(kind,f):
 def p(x,z,w,h,c):face(x,2,z,w,h,c)
 block(0,0,0,25,2,75,5,12,3)
 if kind=='sill':
  canvas()
  block(0,0,0,25,2,15,12,7,2)
  p(0,14,25,2,2);p(0,11,25,1,56);p(0,2,25,2,2)
  return
 if kind in ('lift','express'):
  # Recessed stainless leaves set in blackened steel. A sliver of
  # the illuminated walnut car shows only when the leaves retract.
  express=kind=='express'
  p(0,75,25,75,0);p(0,74,25,2,4)
  p(1,65,23,65,5);p(2,64,21,63,0)
  p(3,61,19,57,40)
  for i in range(4,21,3):p(i,60,2,54,41)
  p(3,61,19,3,23);p(3,27,19,2,56);p(3,28,19,1,58)
  p(3,6,19,4,16)
  gap=[0,0,1,3,5,7,9,10][f]
  for i in range(20):
   if 10-gap<=i<10+gap:continue
   u=i+gap if i<10 else i-gap
   c=(44 if express else 29) if u<10 else (60 if express else 5)
   p(3+i,62,1,60,c)
   if u in (0,9,10,19):p(3+i,62,1,60,2)
   if u in (1,7,11,14,15):p(3+i,62,1,60,45 if express else 30 if u<10 else 6)
   if u not in (0,9,10,19):p(3+i,55-u//2,1,4,58 if express else 30 if u<10 else 11)
  p(2,2,21,2,4);p(2,2,21,1,14)
  p(5,74,15,9,0)
  p(23,35,2,7,7);p(23,34,1,2,20);p(23,31,1,1,1)
  return
 if kind in ('portalA','portalB'):
  # Glazed office doors. A: brushed aluminium and smoked glass.
  # B: walnut and reeded glass. Brass push bar and kick plate on both.
  first=kind=='portalA'
  rim,lit,shade=(5,7,3) if first else (41,43,40)
  pane,glint=(27,29) if first else (29,30)
  p(0,75,25,75,1)
  p(2,74,21,74,rim);p(2,74,1,74,lit);p(22,74,1,74,shade)
  p(4,72,17,6,pane);p(4,72,17,1,glint);p(4,66,17,2,rim)
  p(4,64,17,63,0)
  w=[17,16,14,12,9,6,4,2][f]
  p(21-w,64,w,63,rim)
  if w>4:
   p(21-w,64,1,63,lit)
   p(23-w,61,w-4,45,pane)
   for i in range(23-w,19,2):p(i,60,1,43,glint)
   p(22-w,34,w-2,2,56);p(22-w,34,w-2,1,58)
   p(22-w,9,w-2,7,57);p(22-w,9,w-2,1,58)
  return
 if kind=='pillar':
  block(0,0,0,8,7,75,7,5,3);face(1,7,75,2,75,11)
  return
 if kind=='jobboard':
  p(1,70,24,66,7);p(2,57,22,32,2);p(3,56,20,30,43)
  for x,z,c in [(4,54,13),(13,52,22),(6,40,12),(15,42,14)]:
   p(x,z,7,11,c);p(x+3,z,1,2,18)
   for j in (3,6,8):p(x+1,z-j,4,1,5)
  p(1,22,24,2,17)
 elif kind=='frost':
  p(1,72,24,68,2);p(2,70,22,63,27);p(2,58,22,35,29)
  for z in (57,54,29,26):p(2,z,22,1,30)
  p(6,47,14,8,33);p(8,44,9,1,37);p(8,42,5,1,37)
  p(2,20,22,13,26);p(2,10,22,1,7)
 elif kind in ('battens','insignia'):
  p(0,72,25,68,40)
  for x in range(1,25,3):
   p(x,72,2,68,41);p(x,72,1,68,42)
  p(0,7,25,1,56)
  if kind=='insignia':
   # Meridian's brass monogram on the chairman's walnut panels.
   for x in range(16):
    k=min(x,15-x)
    p(5+x,52-k,1,12 if k<3 else 4,58 if x<8 else 56)
   p(5,34,16,1,57)
  else:
   p(3,50,20,11,26);p(3,50,2,11,29);p(7,46,12,1,14);p(7,43,7,1,7)
 elif kind in ('sky','blinds'):
  p(0,74,25,70,2);p(2,73,23,67,27)
  for y,c in [(66,28),(53,29),(45,11),(40,44)]:p(2,y,23,8,c)
  for x in range(2,25,6):
   height=23+(x*7)%19
   p(x,height,5,height-6,25 if x%4 else 26)
   for h in range(10,height-2,4):
    if (x+h)%3:p(x+1,h,2,1,22 if h%6 else 7)
  p(13,73,1,68,2);p(1,29,24,2,3)
  if kind=='blinds':
   for i in range(14):
    p(1,71-4*i,24,3,12);p(1,71-4*i,24,1,14)
   for x in (5,20):p(x,72,1,55,7)
   p(22,70,1,58,2);p(21,13,3,4,13)
 elif kind in ('walnut','portrait'):
  p(0,72,25,68,41)
  for i in range(0,25,5):
   p(i,72,1,68,40);p(i+1,72,1,68,42)
  p(0,7,25,1,56);p(0,69,25,1,56)
  if kind=='portrait':
   p(4,56,18,27,40);p(5,55,16,25,56);p(6,54,14,23,13)
   p(7,53,12,21,5);p(10,51,6,9,44);p(9,52,8,4,3)
   p(8,40,10,8,1);p(11,42,4,5,12);p(12,40,2,6,18)
 elif kind=='lockers':
  for x in (0,12):
   p(x,71,12,67,4);p(x+1,70,11,65,28)
   for j in range(3):p(x+3,63-j*2,7,1,4)
   p(x+3,53,7,3,13);p(x+2,32,2,6,2);p(x+2,30,2,2,22)
 elif kind=='clockin':
  p(5,55,16,33,3);p(6,54,14,27,6);p(6,30,14,2,1)
  oval(28,36,15,15,1);oval(29,37,13,13,14)
  line(35,43,35,38,1);line(35,43,39,44,1);dot(35,43,19)
  p(8,34,10,6,14);p(8,34,10,1,19)
 elif kind=='tube':
  p(3,74,5,74,4);p(4,74,2,74,11)
  p(16,74,6,74,25);p(17,74,4,74,29)
  p(17,67-f*6,4,10,19);p(17,65-f*6,4,6,13)
  for z in (60,30,12):p(15,z,8,2,3)
  block(1,2,20,13,7,18,13,6,4);face(3,9,36,9,10,1);face(4,9,23,7,1,20)
 p(0,75,25,3,2);p(0,4,25,4,2);p(0,5,25,1,6)
 block(0,0,74,25,6,1,4,2,2);top(1,1,75,23,4,13)

def manager(kind,f):
 # Visitors wear a brass clip instead of the white laboratory coat.
 chief=kind=='calder'
 jacket,edge,skin=(17,16,46) if chief else (26,25,45)
 for x in (21,27):
  rect(x,76,3,15,skin if chief else 2);rect(x,91,4,2,1)
 rect(20,58,10,20,jacket)
 rect(18,60,2,15,edge);rect(30,60,2,15,edge)
 rect(19,72,12,5,edge)
 rect(21,57,9,3,13);rect(24,58,4,9,13)
 if chief:
  rect(19,70,12,11,jacket);rect(18,77,14,5,edge)
  rect(19,68,12,2,1);rect(24,68,3,2,57);rect(25,60,2,5,19)
 else:
  rect(25,59,2,12,18);rect(19,60,2,16,27)
  line(21,60,24,68,4);line(29,60,27,68,4)
  dot(25,72,57);dot(25,75,57)
 rect(20,62,3,4,57);rect(20,63,3,2,14)
 a.head(style='operator' if chief else 'clerk')
 if not chief:
  rect(24,45,6,2,45);rect(24,44,5,1,6)
  rect(23,49,9,1,2);rect(27,49,1,3,2);rect(24,52,7,1,2)
 if f==6:line(25,50,29,50,43)
 shift=1 if f in (2,3,4) else 0
 rect(18,73,3,4,skin)
 rect(20,67-shift,11,8,42 if chief else 40)
 rect(21,65-shift,9,8,14);rect(22,67-shift,7,1,5)
 rect(22,69-shift,5,1,7);rect(29,70-shift,3,4,skin)
 a.im=a.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

def item(kind,f):
 if kind in ('credenza','redbox','roster'):
  case=kind=='roster'
  block(3,3,0,19,12,17,4 if case else 41,5 if case else 40,2)
  block(1,1,17,23,16,3,7 if case else 43,4 if case else 42,40)
  face(2,17,18,22,1,6 if case else 56)
  for i in (5,14):
   face(i,15,15,8,11,6 if case else 41);face(i+2,15,13,4,1,2 if case else 56)
  if case:
   top(5,5,20,15,11,14);top(5,5,20,15,2,18)
   for j in range(4):top(6,8+2*j,20,9+j,1,4)
   block(17,6,20,4,4,3,2,4,2)
  if kind=='redbox':
   block(4,4,20,16,10,5,18,17,16);face(4,14,23,16,1,40)
   for i in (6,16):face(i,14,24,2,3,57)
   top(9,7,25,6,3,57)
 if kind=='club':
  for x in (4,19):
   for y in (4,17):block(x,y,0,2,2,7,41,40,40)
  block(2,3,5,20,16,7,34,32,1);block(3,2,10,18,4,14,35,33,32)
  for x in (3,18):block(x,5,10,3,14,6,41,40,2)
  for x in (7,12,17):face(x,6,21,1,1,32)
 if kind=='lamp':
  oval(15,87,19,9,40);oval(16,86,17,8,56);rect(23,49,3,41,40);rect(24,49,1,40,58)
  for i in range(14):rect(17-i//3,39+i,16+2*(i//3),1,44 if i>11 else 22)
  oval(14,49,22,6,23);oval(17,37,16,5,13)
 if kind=='globe':
  block(6,5,0,13,12,14,42,41,40)
  oval(12,47,27,30,56);oval(14,48,23,27,2);oval(15,50,21,22,27)
  oval(17,53,9,7,36);oval(22,57,6,10,35);oval(29,55,6,5,36)
  line(15,54,35,67,57);line(20,48,29,75,57)
 if kind in ('calder','lyle'):manager(kind,f)
 if kind=='dispatch':
  block(2,2,0,21,15,17,43,42,41);block(1,1,17,23,17,2,44,42,40)
  for j in range(3):
   block(3,4,19+j*4,14,11,2,4,2,1);top(4,5,21+j*4,12,9,14)
   face(4,15,22+j*4,11,1,13)
  block(18,7,19,4,5,5,1,1,2);oval(32,56,6,5,18);rect(34,60,2,6,41)
 if kind in ('counter','log','lunch','crossword','photo','fan','film','scope','board','radio'):
  if kind in ('board','lunch','crossword'):
   # Joined tabletop on recessed steel trestles, with room for knees.
   for y in (4,16):
    block(10,y,0,4,2,17,6,3,2)
   block(0,8,13,25,4,4,42,40,1)
   block(0,1,17,25,18,3,42,41,40)
   face(0,19,20,25,1,44)
  else:
   block(3,3,0,19,12,17,43,42,41)
   face(4,15,15,17,12,41);face(4,15,4,17,1,56)
   block(1,1,17,23,16,3,44,43,40)
  if kind=='board':
   top(6,6,20,12,8,13);top(7,7,20,10,1,1)
  if kind in ('log','counter','crossword','photo'):
   top(4,6,20,13,9,14);top(4,6,20,12,1,18)
   for j in range(3):top(5,8+j*2,20,6+j,1,5)
  if kind=='log':
   block(17,4,20,4,5,4,3,2,1);face(17,7,32,1,10,2)
  if kind=='counter':
   oval(26,64,10,5,2);oval(27,60,8,7,56);rect(30,58,2,3,23)
  if kind=='photo':
   face(12,4,34,10,14,40);face(13,4,33,8,11,13)
   face(15,4,31,4,4,43);face(14,4,27,6,5,5)
  if kind=='crossword':
   for i in range(5):
    for j in range(4):top(5+i*2,7+j*2,20,2,2,1 if (i*2+j)%5==0 else 13)
   top(19,4,20,1,11,19)
  if kind=='lunch':
   block(3,4,20,10,8,6,29,27,26);block(5,4,26,6,2,2,2,4,1)
   top(14,8,20,8,7,13);block(15,9,20,5,4,3,58,56,42)
   oval(26,60,6,7,19);dot(28,59,34)
  if kind=='fan':
   block(8,5,20,9,7,2,4,2,1);rect(24,50,4,19,5)
   oval(14,36,24,23,2);oval(15,37,22,21,7)
   for j in range(3):
    q=(j/3+f/8)*math.tau
    for r in range(2,10):
     x=round(25+(.92*r)*math.cos(q+r*.045));y=round(47+.85*r*math.sin(q+r*.045))
     oval(x-1,y-2,4,5,26)
   for x in range(19,35,4):line(x,40,x,54,5)
   oval(23,45,6,5,2)
  if kind in ('film','scope'):
   block(3,2,20,19,10,17,13,11,6);face(4,12,36,17,14,1)
   face(6,12,34,13,10,34 if kind=='scope' else 30)
   for i in range(12):
    if kind=='scope':face(7+i,12,29+round(math.sin((i+f*2)*.8)*3),1,2,38)
    else:
     for z in range(3):face(7+i,12,33-z*3,1,1,3 if (i+f+z)%7 else 30)
   for j in range(6):top(6+j*2,14,20,1,2,2)
   if kind=='film':
    for x in (20,32):oval(x,44,10,10,3);oval(x+3,47,4,4,13)
  if kind=='radio':
   block(4,3,20,16,11,6,2,5,3);face(5,14,25,12,2,1)
   for x in [17,27]:
    oval(x,60,10,6,13);oval(x+3,61,4,4,4)
   face(18,14,24,2,2,20)
 if kind=='water':
  block(6,6,0,13,12,30,14,12,7);face(8,18,24,9,11,3)
  for x,c in [(9,19),(14,27)]:face(x,18,24,2,4,c)
  oval(17,39,16,22,26);oval(18,40,14,20,29);rect(19,46,11,10,28)
  for i in (0,3):oval(21+i,54-(f+i)%8,2,2,13)
  rect(19,43,2,9,30)
 if kind=='coat':
  # A jacket left on a brass valet stand.
  oval(16,89,18,8,1);oval(17,88,16,7,41);oval(18,88,14,5,56)
  rect(24,43,3,49,41);rect(25,43,1,48,58);oval(23,40,5,5,56)
  for u in (17,33):
   line(25,52,u,47,56);rect(u,44,1,4,58)
  rect(16,51,11,30,16);rect(14,53,4,23,17);rect(18,50,7,29,18)
  rect(19,48,5,4,17);rect(19,52,2,23,19);rect(24,54,2,21,17)
 if kind=='card':
  # The loose copy sits on a sorting table in the concealed archive.
  for x in (3,20):
   for y in (4,17):block(x,y,0,2,2,16,6,3,2)
  block(1,2,16,23,19,2,43,41,40);top(3,4,18,19,14,25)
  top(4,5,18,17,11,14);top(4,5,18,17,2,19)
  for i in range(6):top(6+i*2,8+(i*3)%6,18,1,2,1)

static=['jobboard','frost','battens','insignia','club','lamp','credenza','redbox','roster','globe','sill','dispatch','portrait','pillar','sky','blinds','walnut','lockers','clockin','coat','card','counter','board','log','crossword','lunch','photo','radio']
moving=['portalA','portalB','express','calder','lyle','lift','tube','water','fan','film','scope']
walls=['portalA','portalB','jobboard','frost','battens','insignia','express','sill','portrait','lift','tube','pillar','sky','blinds','walnut','lockers','clockin']
def make():
 # The lower half of the sheet repeats every row in the second wall phase.
 rows=len(static)+len(moving)
 sheet=Image.new('RGBA',(400,216*rows))
 for phase in (0,1):
  a.PHASE=phase
  for j,n in enumerate(static+moving):
   for f in range(8 if n in moving else 1):
    canvas()
    (wall if n in walls else item)(n,f)
    sheet.alpha_composite(a.im,(50*f,108*(j+rows*phase)))
 a.PHASE=0
 sheet.save('plaza.png')
 a.canvas(395,40+120*((len(moving+static)+6)//7),0);a.text(14,11,'MERIDIAN PLAZA',14,2);a.text(256,14,'1958  /  EXTENSION KIT',21)
 for i,n in enumerate(moving+static):
  x=35+(i%7)*54;y=127+120*(i//7)
  a.im.alpha_composite(a.assets['floor_petrol'],(x-25,y-93))
  j=(static+moving).index(n)
  a.im.alpha_composite(sheet.crop((0,j*108,50,j*108+108)),(x-25,y-93))
  a.text(x-len(n)*2,y+17,n.upper(),13)
 a.scaled('furnishings')
if __name__=='__main__':make()
