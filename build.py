import art as a
import motion
from pathlib import Path
from base64 import b64encode
import json, zipfile
assert all(tile.size==(50,108) for tile in a.assets.values())
for name,tile in a.assets.items():
 if name.startswith('floor_'):
  assert tile.getbbox()==(0,81,50,106)
for pose in ('front','back'):
 for frame in range(3):
  for suffix in ('','_L'):
   box=a.assets[f'{pose}{frame}{suffix}'].getbbox()
   assert box[1]==42 and box[3]==93
   if frame==1:assert box==(17,42,33,93)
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
paths=[Path('tiles',name+'.png') for name in a.assets]+list(Path().glob('room?.png'))
paths.append(Path("motion.png"))
images={p.stem:b64encode(p.read_bytes()).decode() for p in paths}
bounds={}
for room in a.data:
 for _,_,name in room['objects']:
  l,t,r,b=a.assets[name].getbbox()
  bounds[name]=[l-25,t-93,r-25,b-93]
html=Path('game.template').read_text().replace('ROOM_JSON',json.dumps(a.data)).replace('IMAGE_JSON',json.dumps(images)).replace('BOUNDS_JSON',json.dumps(bounds)).replace('TRACKS_JSON',json.dumps(list(motion.frames)))
Path('Carbon-Copy.html').write_text(html)
for k,r in enumerate(a.data):
 blocked={(x,y) for x,y,n in r['objects'] if n!='paper'}
 reachable={r['start']}
 for _ in range(56):
  reachable.update({(x+u,y+v) for x,y in reachable for u,v in [(1,0),(0,1),(-1,0),(0,-1)] if 0<=x+u<8 and 0<=y+v<7}-blocked)
 assert not reachable&blocked
 assert all(a.doors[e] in reachable for e in r['links'])
 assert any(n==('console' if k==3 else 'paper') and any(abs(x-i)+abs(y-j)<=1 for i,j in reachable) for x,y,n in r['objects'])
 print(r['name'],len(reachable),'connected')
with zipfile.ZipFile('../Carbon-Copy-50.zip','w',zipfile.ZIP_DEFLATED) as z:
 for path in paths+[Path('tiles',role+'.png') for role in motion.roles]+list(Path().glob('view?.png'))+list(Path().glob('*.py'))+[Path(n) for n in ['game.template','Carbon-Copy.html','plan.json','catalogue.png','proportions.png','motion.gif','staff.png','README.md']]:
  z.write(path)
