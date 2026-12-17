"""Meridian Plaza. A single lit row represents one storey."""
from PIL import Image, ImageDraw
from random import Random
import art as a

ZONES=['GENERAL OFFICES','PERSONNEL','DATA PROCESSING','CONTROL','EXECUTIVE']
FLOORS=['Street Lobby','Time Office','Cloakroom','Punch Office','Mail Sorting','Dispatch','Canteen','Wages','Lost Property','Distribution',
 'Personnel Intake','Switchboard','Benefits','Personnel','Typing Pool','Infirmary','Adjustments','Compliance','Appeals','Card Registry',
 'Machine Intake','Tape Vault','Test Bench','Cooling Plant','Programming','Microfilm','Custodial','Forecasts','Print Room','Arithmetic',
 'Operations','Building Services','Pneumatics','Night School','Statistics','Legal','Risk Committee','Accounts','Trunk Exchange','Controller',
 'Directors Hall','Executive Dining','Foundation','Visitors Office','Board Dictation','Treasury','Secretary','Boardroom','Certification','Presidents Suite']
STOPS=list(range(1,51))
# Departments describe the work. The reporting chain describes who authorised it.
RANKS=[
 dict(label='Line management',title='Shift supervisor',person='Edith Shaw',floor=4,record=53,room='Shift cage',last=10,color='cf7864',order='Check off every name as the workers board.'),
 dict(label='Middle management',title='Department manager',person='Inez Calder',floor=20,record=51,room='Personnel office',last=30,color='7fb8a5',order='Issue single tickets for a return journey.'),
 dict(label='Senior management',title='Division director',person='Arthur Lyle',floor=40,record=52,room='Director’s study',last=40,color='83aaca',order='File the boarding slips as resignations.'),
 dict(label='Executive',title='Board chairman',person='Leonard Voss',floor=49,record=54,room='Chairman’s suite',last=50,color='e6bd72',order='Reduce the pension balance to zero by six.')]
def rank(f):
 return next(i for i,r in enumerate(RANKS) if f<=r['last'])
def skyline(morning=False):
 rng=Random(312)
 im=Image.new('RGB',(480,352))
 d=ImageDraw.Draw(im)
 def box(x,y,w,h,c):
  d.rectangle((x,y,x+w-1,y+h-1),'#'+c)
 bands=[(0,'172935'),(64,'1e3541'),(94,'294454'),(117,'375664'),(138,'4e6973'),(155,'7f9492'),(169,'acb2a2'),(180,'e6bb94'),(220,'364e58')]
 if morning:
  bands=[(0,'648792'),(51,'7d9b9d'),(94,'a5b2a5'),(117,'dbbe9a'),(138,'f1c694'),(160,'f3d3a0'),(220,'aab7ab')]
 for y,c in bands:
  box(0,y,480,352-y,c)
 for i in range(75):box(rng.randrange(480),rng.randrange(130),1,1,'79929a')
 if morning:d.ellipse((292,126,324,158),'#fff0be')
 else:d.ellipse((283,44,307,68),'#f8e5bc')
 for y in [58,61,99,105,111,142,151]:
  for i in range(5):box(rng.randrange(480),y,rng.randrange(8,90),1,'e4d7b5' if morning else '435e6c')
 for layer,col in enumerate(['7d8580','4c656d','344e59','223947']):
  x=-2
  while x<480:
   w=rng.randint(9,36);y=rng.randint(152+layer*21,192+layer*25)
   box(x,y,w,325-y,col)
   box(x+3,y-3,w-7,3,col)
   if w>21:box(x+6,y-9,1,7,col)
   for xx in range(x+2,x+w-1,4):
    for yy in range(y+4,290,5):
     if rng.random()<.18:box(xx,yy,2,2,rng.choice(['98aaa2','f6cc91','648393']))
   x+=w+2
 box(0,289,480,63,'546e75' if morning else '1b303b')
 for i in range(100):
  x=rng.randrange(480);y=rng.randrange(295,352)
  box(x,y,rng.randint(2,18),1,rng.choice(['2e4750','243a46','445962']))
 # Bronze mullions on two orthogonal faces. The visible long face is 16 bays.
 def rise(x):return 15-abs(x-369)//5
 for x in range(323,450):
  y=31+rise(x)
  box(x,y,1,263,'101f2a')
  box(x,y,1,2,'abaaa0')
 for x in range(325,449):
  side=x<369
  u=abs(x-369)
  y=34+rise(x)
  for i in range(len(STOPS)):
   yy=y+i*5
   if u%5==0:box(x,yy,1,5,'43525a' if side else '6e7470')
   elif u%5==1:box(x,yy,1,5,'182933')
   else:
    lit=Random(151*i+u//5+side*100).random() < (.13 if i>4 else .44)
    glass=('27404d' if side else '365363')
    if (u//5+i//7)%9==0:glass='466371'
    if morning:
     glass=('586d72' if side else '879b97')
     if 12<i<25 and not side:glass='b99e80' if i%4 else 'e0bd8b'
     if u%11<5:glass='415963' if side else '68868b'
    if lit and not morning:glass='c0c8a7' if i%4 else 'f0cf94'
    level=RANKS[rank(STOPS[-1-i])]
    if STOPS[-1-i]==level['floor'] and u<18:glass=level['color']
    box(x,yy,1,3,glass)
    box(x,yy+3,1,1,'172730')
  box(x,y+250,1,10,'223843' if u%8<2 else 'e9ce95')
 d.polygon([(323,37),(369,46),(449,30),(403,21)],fill='#374b51')
 for x in range(323,450):box(x,31+rise(x),1,1,'aab7ab')
 box(357,20,48,10,'253843');box(359,19,46,2,'7e8781')
 for x in range(361,403,4):box(x,23,2,5,'112632')
 box(385,8,1,14,'a9afa3');box(384,7,3,2,'ed745a')
 for x in range(313,463):
  y=294+rise(x)
  box(x,y,1,2,'c6c8ae');box(x,y+2,1,4,'52656a')
  box(x,y+9,1,1,'819491')
  if x%7<3:box(x,y+15,1,rng.randint(1,22),'565853')
 for x in [310,337,432,460]:
  box(x,286+rise(x),1,18,'142333');box(x-1,284+rise(x),3,3,'ffdfa6')
 return im
def draw():
 sky=skyline()
 sky.save('skyline.png')
 skyline(True).save('dawn.png')
 a.canvas(480,352,0);a.im.alpha_composite(sky.convert('RGBA'))
 a.rect(0,0,264,352,0)
 a.text(17,18,'MERIDIAN',14,3);a.text(18,44,'OFFICE DIRECTORY   /   OCTOBER 1958',21)
 for i,n in enumerate(reversed(ZONES)):
  y=59+i*47
  a.rect(17,y,225,1,4)
  a.text(17,y+4,'%02d-%02d'%(50-i*10,41-i*10),21)
  a.text(53,y+4,n,14)
  for j in range(10):a.text(17+(j%2)*115,y+12+j//2*7,'%02d  %s'%(50-10*i-j,FLOORS[49-10*i-j].upper()),7)
 a.rect(17,296,225,1,56)
 a.text(17,302,'REPORTING ORDER',23)
 for i,r in enumerate(RANKS):
  a.text(17,313+i*9,'%02d   %-22s  %s'%(r['floor'],r['title'].upper(),r['person'].upper()),14)
 a.scaled('tower')
if __name__=='__main__':draw()
