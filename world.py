"""Compile the playable tower. All geometry is expressed in grid cells."""
from random import Random
from collections import deque
import art, fittings, office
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
  if floor in (6,9,19,25,29,33,38,42,47,49):
   # An elbow around the firm's service core, or a glazed waiting area.
   w,h=cell(8,6)
   car,door=cell(0,4),cell(6,0)
   start=cell(1,4)
   objects={cell(0,2):'plant',cell(4,0):'clockin',cell(7,3):'plant',
            cell(2,0):'sky',cell(1,0):'sky'}
   office.waiting(objects,cell(3,5),'w' if flip else 'n')
   if floor in (6,25,33,38,49):
    # Keep a clear aisle in front of each file bank.
    for i in (1,2,3):
     objects[cell(i,0)]=('files' if tier<3 else 'bank')+('_L' if flip else '')
    objects[cell(4,1)]='water'
   else:
    objects[cell(1,0)]='fan'
    objects[cell(4,0)]='plant'
  else:
   w,h=cell(10,4)
   reverse=floor%5 in (0,3)
   car,door=cell(2,0),cell(8,0)
   if reverse:car,door=door,car
   start=cell(8 if reverse else 2,1)
   # The landing is a waiting space. The reception bell is inside 01.
   objects[cell(0,3)]='plant'
   objects[cell(9,3)]='water' if floor in (2,7,15,26) else 'plant'
   if floor==1:
    objects[0,1]='clock'
    office.waiting(objects,(4,0),'s')
   else:
    objects[cell(5,0)]=['blinds','pillar','sky','tube','clockin'][floor%5]
    if floor%5!=3:office.waiting(objects,cell(5 if reverse else 1,3),'w' if flip else 'n')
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
   objects={(0,1):'files_L',(0,2):'files_L',(4,0):'cards',(3,0):'vent',(5,2):'plant',(1,3):'reader_L',(2,3):'swivel_n_L'}
  elif floor in (4,14,22,30) and not annex:
   model={4:0,14:2,22:1,30:3}[floor]
   for ln in art.rooms[model][3].splitlines():
    n,x,y=ln.split()
    if n!='paper':objects[int(x),int(y)]=n
   feature={4:(0,5),14:(5,2),22:(1,0),30:(7,1)}[floor]
   if floor==4:
    main='reader_L'
    objects[7,5]='plant';objects.pop((7,4))
    for pos in [(5,5),(6,5)]:objects.pop(pos)
    objects[5,0]='divider_red'
    objects[3,0]='files_L'
   if floor==14:objects[6,2]='swivel_n_L'
   # Original study drawings have only two chair views. Use explicit
   # near-side operator positions in the walkable versions.
   if floor==4:objects.update({(5,1):'banker_n',(5,2):'swivel_n',(2,2):'swivel_n_L'})
   if floor==14:
    objects.update({(1,2):'banker_n_L',(2,2):'swivel_n_L'})
    objects.pop((5,3))
   if floor==30:
    objects[6,3]='swivel_n'
    objects.pop((0,0))
    objects[3,0]=objects.pop((1,0))
    for x in (6,7):objects[x-2,0]=objects.pop((x,6))
   if floor==22:objects.pop((6,0))
  elif floor in (1,10,11,21,31,41):
   objects={(0,1):'plant',(2,0):'clockin',(2,2):'in_tray',(4,2):'out_tray',
            (6,0):'plant',(7,4):'water',(3,1):'swivel_s'}
   office.waiting(objects,(0,3),'e')
   if floor==21:
    # The oscilloscope controls face the visitor. Keep that side usable.
    objects.pop((3,1))
   feature=(3,2)
  elif floor in (7,34,42,48):
   objects={(i,3):'board' for i in range(1,7)}
   style='leather' if floor>=40 else 'visitor'
   for i in (1,3,5):
    objects[i,2]=office.sprite(style,'s')
    objects[i,4]=office.sprite(style,'n')
   objects.update({(0,0):'water',(4,0):'counter',(5,0):'fan',(7,0):'plant',(0,6):'plant'})
   feature=(4,3)
  elif floor==20:
   # Card Registry. A staffed counter separates the visitor from the files.
   objects={(i,0):'cards' for i in (1,5)}
   objects.update({(0,3):'files_L',(0,5):'fan',(2,2):'in_tray',
                   (3,2):'log',(3,1):'swivel_s',(5,2):'out_tray',(1,5):'plant',(3,0):'clockin'})
   feature=(4,2)
  elif floor==40:
   # Controller. One bank of machines opposite a pair of visitors' seats.
   objects={(0,0):'cpu',(1,0):'tape',(2,0):'bank',(0,3):'printer_L',
            (3,2):'gauge',(5,2):'gauge',(5,3):'swivel_n',(7,2):'lamp',(1,5):'plant',(5,0):'sky',(6,0):'sky'}
   feature=(4,2)
  elif floor==49:
   # Certification. The master punch is the only machine allowed upstairs.
   objects={(1,0):'globe',(2,0):'sky',(4,0):'sky',(5,0):'sky',(6,0):'plant',
            (0,2):'lamp',(3,2):'credenza',
            (5,2):'credenza',(6,5):'plant'}
   feature=(4,2)
  elif floor in (23,24,25,26,28,29,35,39,50):
   objects={(0,0):'cpu',(1,0):'tape',(2,0):'bank',(0,3):'printer_L',(6,0):'tape',(7,0):'cpu',
            (3,2):'gauge',(4,2):'console',(5,2):'gauge',(5,3):'swivel_n',(6,5):'plant',(1,5):'files'}
   feature=(4,2) if main!='tube' else (0,2)
   if floor==50:
    objects={(1,0):'core',(3,2):'board',(4,2):'console',(5,2):'board',(3,3):'leather_n',
             (0,3):'phone_L',(7,2):'printer',(1,5):'plant',(6,5):'lamp'}
   elif floor%2:objects[1,5]='scope'
  elif floor in (3,9,13,18,27,32,33,38,46):
   # Drawer fronts look down the cross-aisles. Keep each run together.
   runs={3:('files','files','cards'),9:('cards','files','files'),
         13:('cards','cards','files'),27:('files','files','files'),
         32:('files','bank','bank'),33:('files','bank','bank'),
         38:('cards','bank','cards'),46:('files','cards','files')}
   objects={(x,y):model+'_L' for x,model in zip((1,4,6),runs[floor]) for y in range(4)}
   for y in (1,2,3,4):objects[0,y]='lockers'
   # The first cabinet row needs an approach from the cross aisle.
   objects.pop((1,0))
   if floor in (3,9,27):
    # Clear the return area in front of the locker wall.
    for y in range(1,4):objects.pop((1,y))
    objects[0,5]='plant'
    if floor!=3:objects[2,4]='in_tray'
   else:objects[7,5]='lamp' if tier>=3 else 'fan'
   feature=(0,3) if main in fittings.walls else (3,4)
  else:
   objects,main=office.layout(floor,feature,main)
  if floor in (20,40):office.waiting(objects,(7,3),'w',table=False)
  if floor==49:office.waiting(objects,(0,3),'e')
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
  # Keep aisles clear in the four study rooms and at the two service hatches.
  fx,fy=feature
  def clear(x,y):
   if (x,y)!=feature:objects.pop((x,y),None)
  if floor in (4,14,22,30,32,33) and not annex:
   for x in range(min(fx,3),max(fx,3)+1):clear(x,h-2)
   for y in range(fy+1,h-1):clear(fx,y)
   if fx==0:
    for y in range(fy,h-1):clear(1,y)
 # Wall pieces that replace an existing segment must remain on an edge.
 walls=[]
 authored=set(objects)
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
   if (x,y) in objects and objects[x,y] in fittings.walls+['door','vent','signal1','clock']:
    n=objects.pop((x,y))
   if (x,y)==start and n in ('pillar','lockers'):n='transom'
   if i==0 and n in ('pillar','sky'):n='transom'
   if n in ('lockers','pillar') and ((x,y) in objects or (x,y) not in authored):n='transom'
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
 assert len(reachable)+len(occupied)==w*h,(key,'isolated floor tiles')
 office.validate(room,reachable)
 if key<100:
  assert exit_cell in reachable,key
  # Paint the carpet along the actual route. An L-shaped landing wraps
  # the inside corner, whereas an atrium must go around the light well.
  sx,sy=start
  tx,ty=exit_cell
  corner=(tx,sy) if sx==1 else (sx,ty)
  if room.get('gaps') and not room.get('well'):corner=(1,1)
  def segment(a,b):
   assert a[0]==b[0] or a[1]==b[1],key
   return [(x,y) for x in range(min(a[0],b[0]),max(a[0],b[0])+1)
           for y in range(min(a[1],b[1]),max(a[1],b[1])+1)]
  runner=segment(start,corner)+segment(corner,exit_cell)
  assert set(runner)<=reachable,(key,'obstructed runner',set(runner)-reachable)
  room['runner']=sorted(set(runner))
 if any(k=='suite' for x,y,k in points):assert (7,1) in reachable
 for x,y,t in points:
  assert any(abs(i-x)+abs(j-y)<=1 for i,j in reachable),(key,t,x,y)

def furnish(room):
 """Keep evidence and walkable tiles intact when changing the finish."""
 level=room['rank']=rank(room['f'])
 # One dial per room. Keep it clear of filing cabinets and the time clock.
 occupied={(x,y) for x,y,_ in room['objs']}
 has_clock=any(n=='clockin' for _,_,n,_ in room['walls'])
 for cell in room['walls']:
  x,y,n,_=cell
  if n=='clock':
   if has_clock or (x,y) in occupied:cell[2]='glass'
   else:has_clock=True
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
    if item[2]=='water':item[2]='lamp'
 elif room['id']<200:
  for item in room['objs']:
   if any(p[:2]==item[:2] for p in room['points']):continue
   n=item[2]
   if level==3:
    item[2]={'water':'lamp','counter':'credenza'}.get(n,n)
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
