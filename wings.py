"""Every lift stops at a three-by-twelve hall. A is direct, B takes the long way."""
import plans
from office import waiting

def landing(f):
    # Three cars on the back wall. Car 01 is the middle one; the express and
    # service cars stay parked. A opens in the left end wall, B at the far right.
    style='grand' if f in (1,10,20,31,41,50) else 'board' if f>40 else 'blue' if 21<=f<=30 else 'standard'
    points=[[6,0,'lift'],[0,1,'office'],[11,0,'wing']]
    walls=[[3,0,'express',0],[6,0,'lift',0],[9,0,'express',0],[0,1,'portalA',1],[11,0,'portalB',0]]
    pieces={}
    if style=='grand':
        pieces[0,2]='plant'
    elif style=='board':
        pieces[0,0]='lamp'
    if style!='blue':
        waiting(pieces,(4,0),'s',table=False)
        waiting(pieces,(7,0),'s',table=False)
    pieces[10,0]='plant'
    blocked=set(pieces)|{(3,0),(6,0),(9,0),(11,0),(0,1)}
    return dict(id=f,f=f,index=f,w=12,h=3,start=(6,1),name='Lift lobby',landing=style,
                points=points,walls=walls,objs=[[*p,n] for p,n in pieces.items()],
                blocked=sorted(blocked),floor='ivory')

def wing(f):
    # Keep the original long galleries, atria and doglegs as the B routes.
    room=plans.plan(f)
    if room:
        for wall in room['walls']:
            if wall[2]=='lift':wall[2]='door'
        room['points'][0][2]='lobby'
        room['id']=500+f
        room['wing']=True
        if room['name']=='Lift lobby':room['name']='East passage'
        return room

    # The near entrance, far threshold and return path are deliberately
    # consistent while the contents reflect the work of each division.
    w,h=8,6
    objects={}
    if f==1:
        # The 704 installation, shown off to visitors from the street lobby.
        name='Machine room'
        walls=['vent','signal0','signal1','light','signal2','vent','door','glass']
        objects.update({(0,0):'tape',(1,0):'tape',(2,0):'tape',(3,0):'tape',(4,0):'tape',
                        (2,2):'cpu',(3,2):'cpu',(4,2):'core',(7,2):'printer_L',(7,4):'diskpack',
                        (5,3):'console',(5,4):'swivel_n',(0,2):'cards_L'})
    elif f in (2,6,15,16,17,34,35,43,44,47):
        name='Copy pool'
        walls=['reeded','print','reeded','glass','blinds','reeded','door','walnut']
        for x in (2,5):
            objects[x,2]='writing_n' if x==2 else 'typing_n'
            objects[x,3]='swivel_n'
        objects.update({(1,2):'photo',(4,2):'dispatch',(7,4):'lamp',(0,1):'plant'})
    elif 21<=f<=30 or f in (32,33,38,39,49):
        name='Channel control'
        walls=['vent','signal0','signal1','signal2','light','vent','door','glass']
        objects.update({(0,0):'channel',(1,0):'selector',(2,0):'channel',
                        (4,0):'tape',(5,0):'tape',(2,3):'diskpack',(3,3):'diskpack',
                        (5,3):'console',(5,4):'swivel_n'})
    elif f in (3,8,9,11,13,19,37,42):
        name='Records office'
        walls=['walnut','reeded','reeded','print','glass','glass','door','transom']
        for i in (1,3):
            for j in range(3):objects[i,j]='files_L' if i==1 else 'cards_L'
        objects.update({(5,3):'banker_n',(5,4):'swivel_n',(7,3):'coat'})
    else:
        name='Staff lounge' if f<40 else 'Partners lounge'
        walls=['print','walnut','sky','sky','sky','walnut','door','walnut']
        waiting(objects,(2,0),'s',3)
        objects.update({(0,2):'lamp',(1,0):'plant',(7,4):'radio',(6,4):'credenza'})
    edges=[[i,0,n,0] for i,n in enumerate(walls)]
    edges.extend([0,i,n,1] for i,n in enumerate(['walnut','reeded','reeded','print','door','walnut']))
    points=[[0,4,'lobby'],[6,0,'office']]
    return dict(id=500+f,f=f,index=f,w=w,h=h,start=(1,4),name=name,wing=True,
                points=points,walls=edges,objs=[[*p,n] for p,n in objects.items()],
                blocked=sorted(set(objects)|{(0,4),(6,0)}),floor='petrol' if f>30 else 'mist')
