"""Furniture seen along the four axes of a 25-unit bay.

A north-facing sitter looks down the negative y axis. Their desk has its
drawer pulls on the positive y side. Transposing x/y gives the west view.
"""
import art as a
from art import canvas, block, face, top, line, oval, dot, rect, origin, put

seats=('visitor','swivel','leather')
desks=('typing','writing','banker')
directions={'n':(0,-1),'s':(0,1),'w':(-1,0),'e':(1,0)}

def sprite(model,direction):
    return model+'_'+dict(n='n',s='s',w='n_L',e='s_L')[direction]

def chair(model,back):
    canvas()
    swivel=model=='swivel'
    club=model=='leather'
    fabric=(43,41,40) if club else ((28,26,25) if swivel else (20,18,16))
    w=18 if club else 15
    i=(25-w)//2
    if swivel or club:
        # Four feet and a central pivot, picked out against the carpet.
        for x,y in [(4,12),(20,12),(12,4),(12,20)]:
            u,v=origin(x,y,2)
            line(25,88,u,v,2);line(25,87,u,v-1,6)
            rect(u-1,v,3,2,1)
        block(11,11,2,3,3,7,11,3,1)
    else:
        for x in (6,18):
            for y in (6,17):
                block(x,y,0,1,1,10,11,3,2)
                u,v=origin(x,y,0);rect(u-1,v-1,2,2,1)
    if not back:backrest(model,i,w,4,fabric,False)
    block(i,5,8,w,15,3,*fabric)
    top(i+1,7,11,w-2,11,fabric[1])
    if club:
        for x in (i,i+w-2):block(x,6,10,2,13,6,43,40,1)
    if back:backrest(model,i,w,17,fabric,True)
    put(model+('_n' if back else '_s'),True)

def backrest(model,i,w,y,fabric,back):
    if model=='leather':
        block(i,y,10,w,3,16,*fabric)
        face(i+1,y+3,25,w-2,13,40 if back else 41)
        face(i+1,y+3,25,w-2,1,42)
        for x in (i+4,i+9,i+14):face(x,y+3,21,1,1,56)
    elif model=='swivel':
        block(11,y+int(not back)*3,9,3,2,12,5,3,1)
        block(i,y,16,w,3,8,*fabric)
        face(i+1,y+3,23,w-2,1,28)
        if back:
            block(11,y+3,11,3,1,10,11,3,2)
            face(12,y+4,20,1,1,11)
    else:
        for x in (i+1,i+w-2):block(x,y,9,1,2,12,6,2,3)
        block(i,y,14,w,2,7,*fabric)
        face(i+1,y+2,20,w-2,1,19)

def lamp(x,y,h):
    # Opaline shade, brass harp, pull chain and a warm pool on the blotter.
    block(x+2,y, h,6,4,1,57,42,41)
    block(x+4,y+1,h+1,2,2,10,22,56,41)
    block(x+1,y+1,h+10,8,1,1,57,56,41)
    block(x,y,h+10,10,4,3,35,33,32)
    top(x+1,y+1,h+14,8,2,36)
    face(x,y+4,h+10,10,1,23)
    face(x+1,y+4,h+13,6,1,35)
    u,v=origin(x+8,y+4,h+9)
    line(u,v,u,v+4,56);dot(u,v+5,58)

def desk(model,back):
    canvas()
    steel=model=='typing'
    wood=(43,42,40) if not steel else (12,6,3)
    for x in (2,21):
        for y in (4,18):block(x,y,0,2,2,16,6,3,1)
    block(3,17 if back else 4,6,19,1,10,wood[0],wood[1],wood[2])
    for x in ([2,16] if model=='banker' else [2]):
        block(x,4,3,7,15,13,*wood)
        if not back:
            for z in [15,11,7]:
                face(x,19,z,7,1,wood[2]);face(x+2,19,z-1,3,1,11 if steel else 57)
    block(0,2,16,25,19,2,*wood)
    face(0,21,18,25,1,11 if steel else 44)
    if steel:
        # Platen, paper, ribbon cover, sloped keyboard and carriage return.
        y=9 if back else 6
        block(8,y,18,12,9,3,4,3,2)
        block(8,y+(5 if back else 0),21,12,4,3,3,2,1)
        face(9,y+(7 if back else 1),30,9,6,14)
        face(10,y+(7 if back else 1),27,6,1,7)
        for j in range(2):
            for i in range(5):top(9+2*i,y+(1 if back else 5)+j*2,21,1,1,13)
        block(6,y+(7 if back else 1),24,15,1,1,6,3,2)
        top(2,6,18,5,9,14);top(2,7,18,4,1,19)
    else:
        top(4,4 if back else 8,18,17,10,40)
        top(5,5 if back else 9,18,15,8,25 if model=='writing' else 41)
        y=5 if back else 9
        top(9,y,18,9,8,14)
        for i in (1,3,5):top(10,y+i,18,4+i%3,1,10)
        top(7,y,18,1,7,1);top(7,y,18,1,2,58)
        if model=='banker':
            top(2,12 if back else 6,18,7,3,44)
            lamp(1,15 if back else 3,18)
        else:
            for z in (18,20):block(1,14 if back else 3,z,9,6,2,17 if z==20 else 12,40,1)
        block(19,16 if back else 4,18,4,4,4,2,3,1)
        face(20,18 if back else 6,26,1,4,57)
    put(model+('_s' if back else '_n'),True)

def draw_kit():
    for model in (*seats,*desks):
        for back in (False,True):
            (chair if model in seats else desk)(model,back)
        for d in directions:
            key=sprite(model,d)
            a.assets[key].save('tiles/'+key+'.png')
    canvas(410,392,0)
    a.text(14,13,'MERIDIAN  /  OFFICE SERIES',14,2)
    a.text(294,15,'MRL  1958  /  FF-02',22)
    for i,d in enumerate(directions):
        a.text(147+i*70,40,dict(n='UP R',s='DOWN L',w='UP L',e='DOWN R')[d],7)
    for j,model in enumerate((*seats,*desks)):
        v=88+54*j
        rect(14,v-37,382,1,3)
        a.text(15,v-11,model.upper(),14,2)
        for i,d in enumerate(directions):
            for name in ['floor_slate',sprite(model,d)]:
                a.im.alpha_composite(a.assets[name],(128+70*i,v-93))
    a.scaled('office-kit',3)

# (desk x, desk y, facing of the seated employee, model). These are complete
# workstations. Visitors approach from a different side of the work surface.
stations={
    2: [(2,2,'n','writing'),(5,2,'n','typing')],
    6: [(1,2,'w','typing'),(5,2,'n','radio')],
    8: [(2,3,'n','banker'),(5,3,'n','banker')],
    12:[(1,1,'n','phone'),(2,1,'n','phone'),(4,1,'n','phone'),(6,1,'n','phone')],
    15:[(x,y,'n','typing') for y in (2,4) for x in (1,2,5,6)],
    16:[(2,2,'n','writing'),(5,2,'n','photo')],
    17:[(2,2,'s','writing'),(5,2,'s','banker')],
    36:[(2,2,'s','banker'),(5,2,'s','log')],
    37:[(2,3,'e','writing'),(5,3,'w','banker')],
    43:[(2,2,'s','banker'),(5,2,'s','writing')],
    44:[(2,2,'s','banker')],
    45:[(1,2,'s','typing'),(5,2,'s','banker')]
}

def layout(floor,feature,main):
    objects={(0,1):'plant',(2,0):'files',(3,0):'cards',(7,1):'water',(7,5):'plant'}
    if floor==12:
        for x in range(1,7):objects[x,0]='signal1'
        objects[6,4]='fan'
    if floor in (2,8,15,16):
        for x in (1,2,5,6):objects[x,1]='divider_red' if x==6 else 'divider'
    if floor==6:objects.update({(1,3):'phone_L',(6,2):'dispatch'})
    if floor==8:objects[6,3]='log'
    if floor in (17,36,43,44,45):
        objects.update({(1,2):'phone',(5,4):'chair',(6,4):'chair'})
    if floor==37:objects.update({(2,4):'board',(5,4):'board'})
    if floor==44:
        objects.pop((5,4));objects.update({(6,3):'club',(6,4):'club'})
    for x,y,d,kind in stations[floor]:
        dx,dy=directions[d]
        seat=(x-dx,y-dy)
        assert seat!=feature and seat not in objects,(floor,seat)
        objects[x,y]=sprite(kind,d) if kind in desks else kind
        objects[seat]=sprite('leather' if floor>30 else 'swivel',d)
    if main=='desk':main=objects[feature]
    return objects,main

def align(room):
    """Orient legacy seats after passages, evidence and aisle clearances."""
    pieces={(x,y):name for x,y,name in room['objs']}
    blocked=set(map(tuple,room['blocked']))
    tables={'desk','phone','counter','log','lunch','board','crossword','dispatch',
            'reader','redbox','console','gauge','scope','film','radio','roster','photo'}
    def valid(x,y):
        return 0<=x<room['w'] and 0<=y<room['h'] and (x,y) not in blocked
    for p,kind in list(pieces.items()):
        if kind.removesuffix('_L') not in ('chair','chair_blue','club'):continue
        x,y=p
        choices=[]
        for d,(dx,dy) in directions.items():
            dest=(x+dx,y+dy)
            target=pieces.get(dest,'').removesuffix('_L')
            if target in tables or target.split('_')[0] in desks:
                choices.append((10 if target=='desk' else 9,d,dest))
            elif valid(*dest):
                clearance=1
                while clearance<6 and valid(x+dx*(clearance+1),y+dy*(clearance+1)):clearance+=1
                choices.append((clearance,d,None))
        if not choices:
            pieces[p]='plant'
            continue
        _,d,target=max(choices)
        style='leather' if kind=='club' else 'swivel' if target and room['id']>=100 and room['f'] not in (7,34) else 'visitor'
        pieces[p]=sprite(style,d)
        if target and pieces[target].startswith('desk'):
            pieces[target]=sprite('banker' if room['f'] in (4,14) else 'typing',d)
    # Check the final plan, including any evidence swaps and cleared walkways.
    facing={sprite(model,d):delta for model in seats for d,delta in directions.items()}
    for (x,y),name in pieces.items():
        if name not in facing:continue
        dx,dy=facing[name]
        dest=x+dx,y+dy
        model=pieces.get(dest,'').removesuffix('_L')
        assert valid(*dest) or model in tables or model.split('_')[0] in desks,(room['id'],name,dest,model)
    room['objs']=[[*p,n] for p,n in pieces.items()]
