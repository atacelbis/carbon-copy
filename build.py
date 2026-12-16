import art as a
from pathlib import Path
from base64 import b64encode
import json, zipfile
assert all(tile.size==(50,90) for tile in a.assets.values())
for name,tile in a.assets.items():
 if name.startswith('floor_'):
  assert tile.getbbox()==(0,63,50,88)
assert a.assets['front1'].getbbox()==(15,34,34,75)
# Check both grid phases for pinholes between adjacent diamonds.
for shift in (0,1):
 patch=a.Image.new('RGBA',(200,180))
 for i in range(-3,4):
  for j in range(-3,4):
   patch.alpha_composite(a.assets['floor_ivory'],(75+25*(i-j),15+(25*(i+j+shift))//2))
 assert patch.crop((50,65,150,115)).getchannel('A').getextrema()==(255,255)
paths=[Path('tiles',name+'.png') for name in a.assets]+list(Path().glob('room?.png'))
images={p.stem:b64encode(p.read_bytes()).decode() for p in paths}
html=Path('game.template').read_text().replace('ROOM_JSON',json.dumps(a.data)).replace('IMAGE_JSON',json.dumps(images))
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
 for path in paths+list(Path().glob('view?.png'))+list(Path().glob('*.py'))+[Path(n) for n in ['game.template','Carbon-Copy.html','plan.json','catalogue.png','README.md']]:
  z.write(path)
