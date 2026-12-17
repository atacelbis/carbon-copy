"""Modular night-shift hardware, office finishes and lift halls."""
import art as a
from art import canvas, put, block, face, top, oval, rect, dot

def hardware():
    # Console and two peripherals share the same ivory cap and recessed plinth.
    for model in ('selector','diskpack','channel'):
        canvas()
        high=32 if model=='diskpack' else 56
        block(3,4,0,19,15,5,2,1,0)
        block(1,2,4,23,18,high-4,13,13,7)
        block(1,2,high,23,18,2,15,12,7)
        def panel(x,z,w,h,c):face(x,20,z,w,h,c)
        panel(2,high,21,5,14)
        panel(3,high-1,6,2,25);panel(17,high-1,5,2,18)
        for y in range(5,16,2):face(24,y,high-6,1,6,5,True)
        if model=='selector':
            panel(2,50,21,26,0)
            for i in range(5):
                for j in range(6):
                    x=3+j*3
                    panel(x,48-i*4,2,1,22 if (i*5+j*7)%4==0 else 4)
                    panel(x,47-i*4,1,1,20 if i==j else 2)
            panel(2,24,21,18,18);panel(12,24,1,18,16)
            block(1,19,22,23,5,2,12,6,4)
            for x in range(3,22,2):top(x,21,24,1,2,18 if x==19 else 1)
        elif model=='diskpack':
            panel(2,26,21,20,25);panel(3,25,19,16,26)
            panel(8,24,9,2,14);panel(3,13,19,1,1)
            for x in (4,7,10):panel(x,29,2,2,19 if x==4 else 3)
            # Detachable smoked perspex cover over a stack of platters.
            for j in range(7):
                oval(15,54-j,22,10,1 if j%2 else 27)
            oval(15,47,22,10,3);oval(16,47,20,9,28);oval(19,48,14,7,25)
            oval(23,49,6,4,13);rect(17,51,2,6,29)
        else:
            panel(2,50,21,44,18)
            for z in (49,35,21):
                panel(3,z,19,12,17);panel(4,z-1,17,8,1)
                for i in range(5):panel(5+i*3,z-3,2,3,25 if i%2 else 4)
                panel(5,z-6,1,1,23);panel(16,z-10,4,1,13)
        put(model,True)

def interior():
    # Waist-high walnut panelling below reeded glass. One bay holds a
    # mid-century abstract print with a linen mount.
    for name in ('reeded','print'):
        canvas()
        block(0,0,0,25,2,75,5,41,2)
        def panel(x,z,w,h,c):face(x,2,z,w,h,c)
        for i in range(0,25,4):panel(i,72,1,70,42)
        panel(0,75,25,4,1);panel(0,3,25,3,1)
        if name=='reeded':
            panel(0,70,25,45,1)
            for i in (1,13):
                panel(i,69,11,43,28)
                for j in range(0,11,2):
                    panel(i+j,68,1,41,29);panel(i+j,50-j//2,1,10,27)
                panel(i,68,11,2,30)
            panel(0,25,25,1,44)
        else:
            panel(2,62,21,31,0);panel(3,61,19,29,14)
            panel(5,59,15,23,12);panel(5,59,7,15,19)
            panel(12,48,8,12,25);panel(5,42,7,6,56)
            for j in range(12):panel(7+j,56-j,1,2,0)
            panel(5,34,7,1,4)
        put('wall_'+name,True)

def make():
    first=set(a.assets)
    hardware()
    interior()
    for key in a.assets.keys()-first:
        a.assets[key].save('tiles/'+key+'.png')

def lobby(style):
    # A 3 by 12 lift hall: three cars on the back wall at 3, 6 and 9, door A in
    # the left end wall and door B at the far right of the back wall.
    # Keep the near side of the ceiling open so no walkable tile is masked.
    tall=style=='grand'
    top_z=150 if tall else 90
    base=120 if tall else 98
    W=300
    glass=lambda x:False
    canvas(480,352)
    def xy(x,y,z):return 128+x-y,base+(x+y)//2-z
    def plane(x,y,z,w,d,c):
        for i in range(w):
            for j in range(d):
                u,v=xy(x+i,y+j,z)
                rect(u-1,v,2,1,c)
    def pane(x,y,z,w,h,c,left=False):
        for i in range(w):
            u,v=xy(x if left else x+i,y+i if left else y,z)
            rect(u-int(left),v,1,h,c)
    # Flamed stone edge and honed terrazzo. Thin metal joints align with piers.
    pane(0,75,0,W,7,4);pane(W,0,0,75,7,2,True)
    pane(0,75,0,W,1,7);pane(W,0,0,75,1,5,True)
    cold=style=='blue'
    plane(0,0,0,W,75,11 if not cold else 5)
    for i in range(12):
        for j in range(3):
            c=50 if tall else 12 if not cold else 29
            plane(25*i+1,25*j+1,0,24,24,c)
            if tall:
                plane(25*i+2,25*j+1,0,23,1,13)
                if i in (0,1,4,5,7,8,10):plane(25*i+2,25*j+3,0,20,3,13)
    for y in (6,66):plane(0,y,0,W,1,10)
    piers=(1,62,137,212,262,296)
    for x in piers:
        for j in range(19):
            plane(x,j,0,4 if j<12 else 2,1,10 if j<6 else 11)
    # The short return is a dark slatted wall. An inlaid brass mark repeats
    # the stepped silhouette of the tower against the vertical grain.
    for j in range(75):
        pane(0,j,top_z,1,top_z,40 if j%4==0 else 41 if style!='blue' else 2,True)
    pane(0,0,4,75,4,1,True)
    pane(0,0,top_z,75,6,1,True)
    # Mullions, recessed glass and a deep black spandrel under the upper lights.
    for x in range(W):
        c=41 if style=='board' else 2 if tall else 25 if cold else 10
        pane(x,0,top_z,1,top_z,c)
        if not glass(x):
            if x%4==0:pane(x,0,71,1,68,1 if tall or cold else 40)
            elif not cold:pane(x,0,71,1,68,2 if tall else 42)
        else:
            pane(x,0,68,1,61,27 if cold else 28)
            pane(x,0,66,1,4,29)
            pane(x,0,51-(x%25)//2,1,8,29)
            if x%12==0:pane(x,0,69,1,65,1)
            if x%12==1:pane(x,0,69,1,65,4)
        if tall:
            pane(x,0,top_z,1,top_z-69,0)
            pane(x,0,top_z-3,1,61,13 if x<75 else 30)
            pane(x,0,top_z-64,1,3,11)
            if x%25==0:pane(x,0,top_z-3,1,61,7)
            if x%50==0:pane(x,0,top_z-3,2,61,4)
    # Inlaid brass mark repeating the stepped silhouette of the tower.
    for j,h in enumerate([7,12,17,22,17,12,7]):
        pane(28+j*3,0,(75 if tall else 45)+h//2,2,h,57 if j%2 else 44)
    pane(0,0,4,W,4,1)
    pane(0,0,top_z,W,3,1)
    for x in piers:
        pane(x,1,top_z,5,top_z,0)
        pane(x,3,top_z,6 if tall else 4,top_z,1)
        pane(x+(6 if tall else 4),0,top_z,3,top_z,3,True)
        pane(x,3,top_z,1,top_z-1,3)
    # Plain plaster soffit, lit from below. The top plane ends over the glazing.
    depth=36 if tall else 9
    for x in range(W):
        for y in range(75):
            if x>=depth and y>=depth:continue
            u,v=xy(x,y,top_z)
            dot(u,v,14)
    pane(depth,depth,top_z,W-depth,3,3);pane(depth,depth,top_z,75-depth,3,1,True)
    pane(depth,depth,top_z-3,W-depth,1,14);pane(depth,depth,top_z-3,75-depth,1,12,True)
    a.im.save('hall_'+style+'.png')

HALLS=['grand','blue','board','standard']
