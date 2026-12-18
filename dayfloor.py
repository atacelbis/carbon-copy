"""Day Shift: one open office floor of Meridian on an ordinary working day.

The 704 sits behind glass in the back-left corner. Four managers have offices
along the windows, the typing pool fills the middle under its supervisor,
keypunch and verifier work beside the machine room and the programmers have
the right-hand bay. The entrance, mail desk and time clock are at the front.
"""
from office import sprite

W,H=25,16
START=(12,14)

def plan():
    objects={}
    # 704 machine room: five 727 tape units, processor frames, core, console.
    for x in range(5):objects[x,0]='tape'
    objects.update({(1,2):'cpu',(2,2):'cpu',(3,2):'core',(4,2):'printer_L'})
    objects[1,4]='console';objects[1,5]=sprite('swivel','n')
    for y in range(0,6):objects[5,y]='partition_L'
    for x in range(0,5):
        if x!=3:objects[x,6]='partition'
    objects[5,6]='partition_c'
    # Managers' offices behind glass partitions, with a door gap in each front.
    offices=[]
    for i,x0 in enumerate((6,11,16,21)):
        if x0+4<W:
            for y in range(4):objects[x0+4,y]='partition_L'
        for x in range(x0,min(x0+5,W)):
            if x!=x0+2:objects[x,4]='partition_c' if x==x0+4 else 'partition'
        objects[x0+1,1]=sprite('banker','s');objects[x0+1,0]=sprite('leather','s')
        objects[x0+1,2]=sprite('visitor','n')
        objects[x0+3,0]='files'
        offices.append(dict(seat=(x0+1,0),door=(x0+2,4),visit=(x0+2,2)))
    # Typing pool: two rows of four pairs facing the supervisor's desk.
    typists=[]
    for y in (6,9):
        for x in (7,8,10,11,14,15,17,18):
            objects[x,y]=sprite('swivel','s');objects[x,y+1]=sprite('typing','s')
            typists.append((x,y))
    objects[12,12]=sprite('writing','n');objects[12,13]=sprite('swivel','n')
    # Keypunch and verifier, with the card file behind them.
    objects.update({(1,8):'reader',(1,9):sprite('swivel','n'),(3,8):'reader',(3,9):sprite('swivel','n'),
                    (1,11):'reader',(1,12):sprite('swivel','n'),(0,14):'cards_L'})
    # Programmers' bay.
    coders=[]
    for x in (21,23):
        for y in (7,10):
            objects[x,y]=sprite('swivel','s');objects[x,y+1]=sprite('writing','s')
            coders.append((x,y))
    objects[24,13]='files'
    # Front of house.
    objects.update({(8,14):'counter',(20,14):'water',(5,14):'coat',(24,0):'plant',(19,12):'plant'})
    walls=[[x,0,n,0] for x,n in enumerate(['vent','signal0','signal1','signal2','vent']+
          ['walnut','sky','sky','sky','walnut']*4)]
    walls+=[[0,y,n,1] for y,n in enumerate(['transom','light','vent','light','vent','light','walnut','reeded',
          'reeded','clock','reeded','print','reeded','walnut','clockin','walnut'])]
    places=dict(offices=offices,typists=typists,supervisor=(12,13),coders=coders,
                console=(1,5),keypunch=[(1,9),(3,9)],verifier=(1,12),tapes=[(x,1) for x in range(5)],
                printer=(4,3),machine_door=(3,6),mail=(8,13),cooler=(20,13),clock=(1,14),
                trays=dict(keypunch=(2,10),console=(2,5),typing=(12,11)),door=START)
    return dict(id=900,f=12,index=12,w=W,h=H,start=START,name='Day shift',day=True,
                points=[],walls=walls,objs=[[*p,n] for p,n in objects.items()],
                blocked=sorted(set(objects)),floor='mist',places=places)

# Recoloured staff: dresses, suits and shirt-sleeves, with different hair.
# Each entry is (key, base role, {palette index: replacement index}).
LOOKS=[
 ('dress_green','operator',{}),
 ('dress_red','operator',{35:18,33:16,40:0}),
 ('dress_blue','operator',{35:27,33:25,40:58}),
 ('dress_ochre','operator',{35:57,33:56,40:1}),
 ('dress_plum','operator',{35:17,33:40,40:41}),
 ('dress_grey','operator',{35:5,33:3,40:6}),
 ('suit_blue','clerk',{}),
 ('suit_char','clerk',{27:3,26:2,6:0}),
 ('suit_brown','clerk',{27:41,26:40,6:40}),
 ('shirt_tan','technician',{}),
 ('shirt_white','technician',{57:13,56:12,0:40}),
 ('shirt_blue','technician',{57:28,56:26,0:1}),
]

def partition():
    # A full-bay glazed office partition on the tile's centre line, so a run of
    # them joins up. The mirror runs along y; the corner carries both.
    import art as a
    from art import canvas, face, block
    canvas()
    block(0,11,0,25,2,4,5,3,2)
    face(0,13,22,25,18,26);face(0,13,22,25,2,25)
    face(0,13,44,25,22,27);face(0,13,44,25,2,5)
    for x in (0,12,24):face(x,13,46,1,46,3)
    for x in range(2,24,4):face(x,13,40,1,8,28)
    a.assets['partition']=a.im.copy()
    a.assets['partition_L']=a.im.transpose(a.Image.Transpose.FLIP_LEFT_RIGHT)
    corner=a.assets['partition_L'].copy();corner.alpha_composite(a.assets['partition'])
    a.assets['partition_c']=corner
    for n in ('partition','partition_L','partition_c'):a.assets[n].save('tiles/'+n+'.png')

def sprites():
    import art as a, motion
    partition()
    for key,role,swap in LOOKS:
        im=motion.staff(role)
        table={a.P[k]:a.P[v] for k,v in swap.items()}
        px=im.load()
        for j in range(im.height):
            for i in range(im.width):
                c=px[i,j]
                if c[3] and c[:3] in table:px[i,j]=(*table[c[:3]],c[3])
        a.assets['day_'+key]=im
        a.assets['day_'+key+'_L']=im.transpose(a.Image.Transpose.FLIP_LEFT_RIGHT)
        for name in ('day_'+key,'day_'+key+'_L'):a.assets[name].save('tiles/'+name+'.png')
