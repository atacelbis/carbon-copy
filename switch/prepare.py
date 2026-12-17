"""Assemble game sources and original assets for the nx.js runtime."""
from pathlib import Path
from PIL import Image, ImageDraw
import json
from shutil import copyfile

root=Path(__file__).resolve().parent
def prepare(game,modules,paths,wire,bounds,tracks):
    dest=root/'romfs'
    dest.mkdir(exist_ok=True)
    expected={'main.js',*(p.name for p in paths.values()),*(p.name for p in wire.values())}
    extra={p.name for p in dest.iterdir()}-expected
    if extra:
        raise ValueError(f'Unexpected files in Switch build directory: {sorted(extra)}')
    def assets(files):
        for path in files.values():
            copyfile(path,dest/path.name)
        return {k:'romfs:/'+p.name for k,p in files.items()}
    data=dict(world=game,images=assets(paths),wire=assets(wire),bounds=bounds,tracks=tracks)
    colors=Path('game.template').read_text().splitlines()
    js=[next(s for s in colors if s.startswith('const ink='))]
    for key,value in data.items():
        js.append('const '+key+'='+json.dumps(value,separators=(',',':')))
    for name in ['switch/host',*modules,'switch/display']:
        js.append(Path(name+'.js').read_text(encoding='utf8'))
    (dest/'main.js').write_text('\n'.join(js),encoding='utf8')
    # Midnight tower with a red punched-card tab.
    icon=Image.open('skyline.png').crop((242,0,480,238))
    icon=icon.resize((128,128),Image.Resampling.NEAREST)
    draw=ImageDraw.Draw(icon)
    draw.rectangle((6,8,42,32),'#b64242')
    for x in (11,26):
        draw.rectangle((x,13,x+11,26),'#f5f1d9')
        draw.rectangle((x+3,16,x+11,23),'#b64242')
    for x in range(8,41,4):draw.point((x,30),'#f6dc9a')
    icon.resize((256,256),Image.Resampling.NEAREST).save(root/'icon.jpg',quality=95,subsampling=0)
