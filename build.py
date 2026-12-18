import art as a
import motion
import office
office.draw_kit()
import meridian
meridian.make()
for style in meridian.HALLS:meridian.lobby(style)
from pathlib import Path
from base64 import b64encode
import json, sys, zipfile
assert all(tile.size==(50,108) for tile in a.assets.values())
for name,tile in a.assets.items():
 if name.startswith('floor_'):
  assert tile.getbbox()==(0,81,50,106)
for pose in ('front','back'):
 for frame in range(3):
  for suffix in ('','_L'):
   if pose=='front':
    tile=a.assets[f'{pose}{frame}{suffix}']
    assert all(tile.getpixel((x,y))[:3]==a.P[19] for y in range(57,70) for x in (24,25))
   box=a.assets[f'{pose}{frame}{suffix}'].getbbox()
   assert box[1]==42 and box[3]==93
   if frame==1:assert box==(18,42,32,93)
for name,frames in motion.frames.items():
 assert len(frames)==8 and len({im.tobytes() for im in frames})>=4,name
for x in (25,29):
 assert a.assets['front1'].getpixel((x,50))[:3]==a.P[0]
for name,tile in a.assets.items():
 assert all(rgb[:3] in a.P for _,rgb in tile.getcolors(64) if rgb[3]),name
for k in range(len(a.rooms)):
 with a.Image.open(f'view{k}.png') as view:
  assert view.getcolors(52) is not None, 'Room exceeds palette budget'
# Check both grid phases for pinholes between adjacent diamonds.
for shift in (0,1):
 patch=a.Image.new('RGBA',(200,180))
 for i in range(-3,4):
  for j in range(-3,4):
   patch.alpha_composite(a.assets['floor_ivory'],(75+25*(i-j),-3+(25*(i+j+shift))//2))
 assert patch.crop((50,65,150,115)).getchannel('A').getextrema()==(255,255)
# Second wall phase, saved with a tilde. The renderer uses it on odd diagonals.
first={k:v for k,v in a.assets.items()}
a.PHASE=1
for n in a.WALLS:a.wall(n)
meridian.interior()
motion.frames['door~']=[motion.door(i) for i in range(8)]
for k,v in list(a.assets.items()):
 if k.startswith('wall_') and v is not first.get(k):
  stem,mirror=(k[:-2],'_L') if k.endswith('_L') else (k,'')
  a.assets[stem+'~'+mirror]=v;a.assets[k]=first[k]
  v.save('tiles/'+stem+'~'+mirror+'.png')
a.PHASE=0
sheet=a.Image.new('RGBA',(400,len(motion.frames)*108))
for row,strip in enumerate(motion.frames.values()):
 for i,frame in enumerate(strip):sheet.alpha_composite(frame,(50*i,108*row))
sheet.save('motion.png')
import world, tower, fittings
tower.draw()
fittings.make()
game=world.compile_all()
import dayfloor
dayfloor.sprites()
game['day']=dayfloor.plan()
world.check_room(game['day'])
Path('tower-plan.json').write_text(json.dumps(game['rooms'],indent=1))
def encode(path):return b64encode(path.read_bytes()).decode('ascii')
paths={p.stem:p for p in sorted(Path('tiles').glob('*.png'))}
for name in ['motion','plaza','skyline','dawn']+['hall_'+style for style in meridian.HALLS]:
 paths[name]=Path(name+'.png')
images={n:encode(p) for n,p in paths.items()}
bounds={}
for name,tile in a.assets.items():
 l,t,r,b=tile.getbbox()
 bounds[name]=[l-25,t-93,r-25,b-93]
recordings={p.stem:p for p in sorted(Path('wire').glob('*.mp3'))}
wire={n:encode(p) for n,p in recordings.items()}
assert set(map(int,wire))==set(world.c.voices)
html=Path('game.template').read_text(encoding='utf8')
modules=['lettering','score','night','machines','day','gamepad','lift','render']
for name in modules+['browser']:
 tag='GAME' if name=='night' else name.upper()
 html=html.replace(tag+'_JS',Path(name+'.js').read_text(encoding='utf8'))
for tag,data in [('WORLD',game),('IMAGE',images),('BOUNDS',bounds),('TRACKS',list(motion.frames)),('WIRE',wire)]:
 html=html.replace(tag+'_JSON',json.dumps(data,separators=(',',':')))
Path('Carbon-Copy.html').write_text(html,encoding='utf8')
print('Built',len(game['rooms']),'spaces and',len(game['entries']),'records')
# Keep the smaller download reproducible and independent of the source gallery.
release=Path('downloads/Carbon-Copy-Meridian.zip')
release.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(release,'w') as z:
 for name in ['Carbon-Copy.html','PLAY.txt','OPERATOR.md','tower.png','furnishings.png','office-kit.png']:
  info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
  info.create_system=3
  info.external_attr=0o100644<<16
  z.writestr(info,Path(name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)

if '--switch' in sys.argv:
 from switch.prepare import prepare
 prepare(game,modules,paths,recordings,bounds,list(motion.frames))
