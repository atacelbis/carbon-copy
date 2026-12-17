"""Compile the playable tower. All geometry is expressed in grid cells."""
from random import Random
from collections import deque
import art, fittings
from tower import FLOORS,ZONES,STOPS,RANKS,rank
import plans
import casebook as c

def band(f):return min((f-1)//10,4)
def wall(f,i,rng):
 bank=band(f)
 return rng.choice([
  ['transom','transom','blinds','glass','sky','vent'],
  ['lockers','transom','glass','blinds','clock','transom'],
  ['vent','glass','light','signal1','vent','light'],
  ['sky','blinds','pillar','transom','sky','glass'],
  ['walnut','sky','sky','walnut','blinds','walnut']][bank])
def compile_room(key):
 floor=key%100
 corridor=key<100
 annex=key>=200
 index=floor+(100 if annex else 0)
 tier=band(floor)
 rng=Random(key*1958)
 flip=floor%2==0
 def cell(x,y):return (y,x) if flip else (x,y)
 name=FLOORS[floor-1]
 objects={}
 points=[]
 if corridor:
  title='Lift hall'
  if floor in (6,9,14,19,22,25,29,33,36,38,42,45,47,49,50):
   # An elbow around the firm's service core, or a glazed waiting area.
   w,h=cell(8,6)
   car,door=cell(0,4),cell(6,0)
   start=cell(1,4)
   objects={cell(0,1):'plant',cell(3,0):'clockin',cell(4,5):'chair',cell(6,5):'chair_blue',
            cell(7,3):'plant',cell(2,0):'sky',cell(1,0):'sky'}
   if floor in (6,14,25,33,38,45,49):
    for i in (1,2,3):
     for j in (1,2):objects[cell(i,j)]='files' if tier<3 else 'bank'
    objects[cell(4,1)]='water'
   else:
    for i in (2,3,4):objects[cell(i,2)]='counter' if i==3 else 'board'
    objects[cell(4,1)]='chair_blue'
    objects[cell(1,2)]='fan' if tier<4 else 'plant'
  else:
   w,h=cell(10,4)
   reverse=floor%5 in (0,3)
   car,door=cell(2,0),cell(8,0)
   if reverse:car,door=door,car
   start=cell(8 if reverse else 2,1)
   objects[cell(0,2)]=['plant','water','tube','lockers','pillar'][floor%5]
   objects[cell(5,0)]=['blinds','pillar','sky','tube','clockin'][floor%5]
   objects[cell(4,3)]=['plant','chair','chair_blue','plant','chair'][floor%5]
   objects[cell(9,3)]=['water','plant','plant','plant','chair_blue'][floor%5]
   if floor%3:objects[cell(1,3)]='chair_blue'
   if floor%4==0:objects[cell(6,3)]='counter'
   if floor==1:objects[cell(0,2)]='counter'
  points=[[*car,'lift'],[*door,'office']]
  objects[car]='lift'
  objects[door]='door'
 else:
  w,h=(6,5) if annex else (8,7)
  title=c.annex[floor] if annex else name
  start=(3,h-1)
  points.append([*start,'exit'])
  main=c.entries[index][0]
  feature=(0,3) if main in fittings.walls else ((2,1) if annex else [(2,2),(5,2),(4,1),(1,3),(5,3)][floor%5])
  if annex:
   objects={(0,1):'files',(0,2):'files',(1,0):'cards',(3,0):'vent',(5,1):'plant',(1,3):'reader_L',(4,3):'chair'}
  elif floor in (4,14,22,30):
   model={4:0,14:2,22:1,30:3}[floor]
   for ln in art.rooms[model][3].splitlines():
    n,x,y=ln.split()
    if n!='paper':objects[int(x),int(y)]=n
   feature={4:(0,5),14:(5,2),22:(1,0),30:(7,1)}[floor]
   if floor==4:main='reader_L'
  elif floor in (1,10,11,21,31,41):
   objects={(0,1):'plant',(0,4):'chair_blue_L',(0,5):'chair_blue_L',(1,0):'clockin',
     (2,2):'counter',(3,2):'counter',(4,2):'counter',(3,1):'chair',(6,0):'plant',(7,4):'water',(6,5):'chair',(1,5):'plant'}
   feature=(3,2)
  elif floor in (7,34,42,48):
   objects={(i,3):'board' for i in range(1,7)}
   objects.update({(i,j):'chair' if j==2 else 'chair_blue_L' for i in (1,3,5) for j in [2,4]})
   objects.update({(0,0):'water',(4,0):'counter',(5,0):'fan',(7,0):'plant',(0,6):'plant'})
   feature=(4,3)
  elif floor==20:
   # Card Registry. A staffed counter separates the visitor from the files.
   objects={(i,0):'cards' for i in (1,2,5)}
   objects.update({(0,2):'files',(0,3):'files',(1,2):'fan',(2,2):'counter',
                   (3,2):'log',(4,1):'chair',(5,2):'counter',(6,4):'chair_blue',
                   (6,5):'chair_blue',(1,5):'plant',(3,0):'clockin'})
   feature=(4,2)
  elif floor==40:
   # Controller. One bank of machines opposite a pair of visitors' seats.
   objects={(0,0):'cpu',(1,0):'tape',(2,0):'bank',(0,3):'printer_L',
            (3,2):'gauge',(5,2):'gauge',(4,1):'chair',(6,4):'club',(6,5):'club',
            (6,3):'lamp',(1,5):'plant',(5,0):'sky',(6,0):'sky'}
   feature=(4,2)
  elif floor==49:
   # Certification. The master punch is the only machine allowed upstairs.
   objects={(1,0):'globe',(2,0):'sky',(4,0):'sky',(5,0):'sky',(6,0):'plant',
            (0,3):'lamp',(1,3):'club',(1,4):'club',(3,2):'credenza',
            (5,2):'credenza',(4,1):'club',(6,5):'plant'}
   feature=(4,2)
  elif floor in (23,24,25,26,28,29,35,39,50):
   objects={(0,0):'cpu',(1,0):'tape',(2,0):'bank',(0,3):'printer_L',(6,0):'tape',(7,0):'cpu',
            (3,2):'gauge',(4,2):'console',(5,2):'gauge',(5,3):'chair',(6,5):'plant',(1,5):'files'}
   feature=(4,2) if main!='tube' else (0,2)
   if floor==50:
    objects={(1,0):'core',(3,2):'board',(4,2):'console',(5,2):'board',(4,1):'chair',
             (0,3):'phone_L',(7,2):'printer',(1,5):'plant',(6,5):'chair_blue'}
   elif floor%2:objects[1,5]='scope'
  elif floor in (3,9,13,18,27,32,33,38,46):
   objects={(x,y):rng.choice(['cards','files','bank']) for x in (1,4,6) for y in range(4)}
   for y in (1,2,3,4):objects[0,y]='lockers'
   objects[5,5]='fan'
   feature=(0,3) if main in fittings.walls else (3,4)
  else:
   objects={(0,1):'plant',(2,0):'files',(3,0):'cards',(7,1):'water',(7,5):'plant'}
   for i in range(2 if tier<4 else 1):
    x=1+i*4
    y=rng.choice([1,2,3])
    objects[x,y]=rng.choice(['desk','phone','photo','crossword'])
    objects[x+1,y]=rng.choice(['fan','log','lunch','phone','desk'])
    objects[x,y+1]=rng.choice(['chair','chair_blue','coat'])
    if tier<4:
     objects[x,y-1]='divider'
     objects[x+1,y-1]='divider_red' if i else 'divider'
   if tier==4:objects.update({(5,2):'board',(5,3):'chair',(0,5):'plant',(5,5):'chair_blue'})
   if floor==12:objects.update({(i,0):'phone' for i in range(1,7)})
  if floor==43 and not annex:
   # The photograph hangs on the concealed panel itself.
   feature=(0,3)
   main='portrait'
  if floor==17 and not annex:
   for y in (1,2,4,5):objects[0,y]='sky'
  if not annex and any(r['floor']==floor for r in RANKS):
   # Release the private office from the local machine on this same floor.
   objects[7,0]='door'
   objects.pop((7,1),None)
   points.append([7,0,'suite'])
  objects[feature]=main
  points.append([*feature,'record'])
  if floor in c.annex and not annex:
   # The evidence itself is a movable fixture.
   points.append([*feature,'passage'])
  objects.pop(start,None)
  # A clear approach to the featured object and the two sides of the room.
  fx,fy=feature
  def clear(x,y):
   if (x,y)!=feature:objects.pop((x,y),None)
  for x in range(min(fx,3),max(fx,3)+1):clear(x,h-2)
  for y in range(fy+1,h-1):clear(fx,y)
  if fx==0:
   for y in range(fy,h-1):clear(1,y)
 # Wall pieces that replace an existing segment must remain on an edge.
 walls=[]
 for d,count in enumerate((w,h)):
  for i in range(count):
   if i==0 and d:
    walls.append([0,0,'transom',1]);continue
   x,y=((0,i) if d else (i,0))
   n=wall(floor,i,rng)
   if not corridor and (floor in (30,50) or annex):n='signal'+str(i%3) if i>=3 else 'vent'
   if floor==50 and d:n='sky'
   if floor==43 and d and not corridor:n='walnut'
   if floor==17 and d and not corridor:n='sky'
   if corridor and ((d==1)==flip):n=['transom','lockers','vent','sky','walnut'][tier]
   if (x,y) in objects and objects[x,y] in fittings.walls+['door','vent']:
    n=objects.pop((x,y))
   if (x,y)==start and n in ('pillar','lockers'):n='transom'
   if i==0 and n in ('pillar','sky'):n='transom'
   walls.append([x,y,n,d])
 # Decorative wall elements outside an edge are replaced by free-standing equivalents.
 for pos,n in list(objects.items()):
  if n in fittings.walls:objects[pos]='plant'
 occupied=set(objects)|{(x,y) for x,y,n,d in walls if n in ('door','lift','tube','lockers','clockin','pillar')}
 occupied.update((x,y) for x,y,t in points if t!='exit')
 return dict(id=key,f=floor,w=w,h=h,name=title,start=start,points=points,walls=walls,
             objs=[[*p,n] for p,n in objects.items()],blocked=sorted(occupied),
             floor=('mist' if tier<3 else 'cold') if corridor else ['petrol','ivory','cold','mist','petrol'][tier],
             index=index)

def check_room(room):
 key,w,h,start,points=[room[k] for k in ('id','w','h','start','points')]
 occupied=set(map(tuple,room['blocked']))
 assert start not in occupied,(key,start)
 if key<100:
  a,b=points[1][:2]
  exit_cell=(1,b) if a==0 else (a,1)
 reachable={start}
 queue=deque([start])
 while queue:
  x,y=queue.popleft()
  for i,j in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
   if 0<=i<w and 0<=j<h and (i,j) not in occupied|reachable:
    reachable.add((i,j));queue.append((i,j))
 if key<100:assert exit_cell in reachable,key
 if any(k=='suite' for x,y,k in points):assert (7,1) in reachable
 for x,y,t in points:
  assert any(abs(i-x)+abs(j-y)<=1 for i,j in reachable),(key,t,x,y)

def furnish(room):
 """Keep evidence and walkable tiles intact when changing the finish."""
 level=room['rank']=rank(room['f'])
 if 200<=room['id']<300:return
 # Replace props in-place. Even a corridor without loose furniture gets a
 # characteristic notice board, frosted panel, slat wall or brass insignia.
 panel=['jobboard','frost','battens','insignia'][level]
 for cell in sorted(room['walls'],key=lambda p:abs(p[0]+p[1]-3)):
  x,y,n,d=cell
  if x+y and n in ('transom','glass','sky','walnut','vent','blinds','light') and not any(p[:2]==[x,y] for p in room['points']):
   cell[2]=panel
   break
 if room['id']<100:
  room['floor']=['mist','ivory','cold','petrol'][level]
  if level>=2:
   for item in room['objs']:
    if item[2] in ('chair','chair_blue'):item[2]='club'
    elif item[2]=='counter':item[2]='credenza'
    elif item[2]=='water':item[2]='lamp'
 elif room['id']<200:
  for item in room['objs']:
   if any(p[:2]==item[:2] for p in room['points']):continue
   n=item[2]
   if level==3:
    item[2]={'chair':'club','chair_blue':'club','chair_blue_L':'club','water':'lamp',
             'files':'credenza','cards':'globe','counter':'credenza'}.get(n,n)
   if level==2 and n=='water':item[2]='lamp'
 # Distinguish public workrooms, managerial offices and secret rooms.
 if room['id']>=300:room['private']=True

def compile_all():
 rooms={i:plans.plan(i) or compile_room(i) for i in [*STOPS,*(i+100 for i in STOPS),217,233,243,*(300+r["floor"] for r in RANKS)]}
 for room in rooms.values():
  furnish(room)
  check_room(room)
 return dict(rooms=rooms,ranks=RANKS,stops=STOPS,names=FLOORS,zones=ZONES,entries=c.entries,route=c.route,locks=c.locks,items=c.items,meetings=c.meetings,
             annex=c.annex,endings=c.endings,readers=c.readers,film=c.film,extra=fittings.static+fittings.moving,animated=fittings.moving)
if __name__=='__main__':print(len(compile_all()['rooms']))
