"""Rooms cut out of a grid. Cells outside the footprint never render or collide."""
from tower import FLOORS

def plan(key):
 f=key%100
 seats={}
 def put(x,y,n):seats[x,y]=n
 def rect(w,h):return {(x,y) for x in range(w) for y in range(h)}
 def trim(x,y,w,h):cells.difference_update({(x+i,y+j) for i,j in rect(w,h)})
 floor='ivory'
 name='Lift lobby' if key<100 else FLOORS[f-1]
 wall=['glass','transom','glass','blinds']
 if key in (5,12,22,30,36,45,48):
  # The drop ceiling continues along both orientations of the skybridge.
  size={5:15,12:20,22:24,30:16,36:18,45:21,48:15}[key]
  def turn(x,y):return (x,y) if key in (5,22,36,48) else (y,x)
  cells={turn(i,j) for i,j in rect(size,3)}
  car,door,start=turn(1,0),turn(size-2,0),turn(1,1)
  for i in range(3,size-2,6):
   seats[turn(i,2)]='plant' if i%4==3 else 'chair_blue'
   seats[turn(i+1,2)]='chair' if i%4==3 else 'chair_blue'
  wall=['sky','sky','pillar','blinds','sky','sky']
  if key in (22,30):wall=['signal1','signal0','vent','glass','light']
  floor='mist'
  name='Glass bridge' if key not in (22,30) else 'Relay gallery'
 elif key in (4,14,18,27,31,40,46,51):
  # A deep inside corner, the short wing runs behind the elevator.
  w=10 if key in (51,18,40) else 8
  cells=rect(w,8);trim(3,3,w-3,5)
  car,door,start=(0,6),(w-2,0),(1,6)
  if key in (14,27,46):car,door,start=door,car,(w-2,1)
  put(0,1,'plant');put(0,3,'chair_blue');put(0,4,'chair_blue')
  put(3,0,'counter');put(4,0,'log');put(w-1,2,'water')
  put(2,7,'plant')
  if key==51:
   wall=['blinds','sky','sky','clock','glass']
   put(1,0,'files');put(2,0,'files');put(6,0,'fan')
   name='Section landing'
  floor='mist'
 elif key in (10,20,41,50,52):
  # A cut-out light well ringed by the circulation path.
  cells=rect(9,8);trim(3,3,3,3)
  car,door,start=(0,6),(7,0),(1,6)
  wall=['walnut','sky','sky','sky','blinds'] if key>40 else ['glass','transom','clock']
  put(1,1,'counter');put(2,1,'board');put(4,0,'fan')
  put(0,2,'plant');put(1,0,'chair');put(8,7,'plant')
  put(7,6,'chair_blue');put(7,5,'chair_blue')
  floor='petrol'
  name='Atrium lobby'
 elif key==119:
  cells=rect(2,2);start=(1,1);record=(0,0)
  wall=['walnut','glass','blinds'];put(*record,'phone')
  name='Appeals booth'
 elif key in (105,118,128,147):
  cells=rect(4,3);start=(2,2)
  record=(0,1) if key==105 else (1,0)
  put(*record,{105:'tube',118:'log',128:'scope',147:'desk'}[key])
  put(3,0,'cards');put(3,1,'files')
  if key==147:wall=['walnut','sky']
 elif key==151:
  cells=rect(9,5);trim(0,3,3,2);trim(7,3,2,2)
  start=(4,4);record=(3,1)
  wall=['sky','sky','blinds','clock','transom','glass']
  for x in (0,1,7,8):put(x,0,'files')
  put(5,0,'fan');put(2,1,'board');put(2,2,'log')
  put(3,2,'dispatch');put(5,2,'phone');put(7,2,'plant')
  put(*record,'calder')
 elif key==152:
  cells=rect(8,7);trim(5,0,3,2);trim(0,5,2,2)
  start=(3,6);record=(4,2)
  wall=['walnut','walnut','sky','sky','sky','sky']
  for i in [1,2,3]:put(i,3,'board')
  put(3,2,'chair');put(1,4,'chair_blue');put(0,1,'plant')
  put(5,3,'radio');put(6,3,'dispatch');put(7,5,'plant')
  put(6,5,'chair');put(6,6,'chair_blue');put(*record,'lyle')
  floor='petrol'
 else:return
 w=max(x for x,y in cells)+1;h=max(y for x,y in cells)+1
 gaps=sorted(rect(w,h)-cells)
 if key<100:
  put(*car,'lift');put(*door,'door')
  points=[[*car,'lift'],[*door,'office']]
 else:points=[[*start,'exit'],[*record,'record']]
 walls=[]
 occupied=set(seats)
 assert occupied<=cells,(key,occupied-cells)
 for x,y in sorted(cells):
  for d,neighbour in enumerate(((x,y-1),(x-1,y))):
   if neighbour in cells:continue
   piece=wall[(x+y+d)%len(wall)]
   if x and y:piece='sill'
   if seats.get((x,y)) in ('lift','door','tube') and d==int(x==0):
    piece=seats.pop((x,y))
   walls.append([x,y,piece,d])
 return dict(id=key,f=f,w=w,h=h,name=name,start=start,points=points,walls=walls,
   objs=[[*p,n] for p,n in seats.items()],blocked=sorted(occupied|set(gaps)),
   gaps=gaps,well=[3,3,3] if name=='Atrium lobby' else None,floor=floor,index=f)
