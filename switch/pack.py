"""Ship the standalone application, player guide and runtime license."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

release=Path('../downloads/Carbon-Copy-Switch.zip')
files={'switch/carbon-copy/carbon-copy.nro':Path('carbon-copy.nro'),
       'PLAY.txt':Path('PLAY.txt'),
       'nx.js-LICENSE.txt':Path('node_modules/@nx.js/nro/LICENSE')}
with ZipFile(release,'w') as archive:
    for name,path in files.items():
        archive.writestr(ZipInfo(name),path.read_bytes(),compress_type=ZIP_DEFLATED)
with ZipFile(release) as archive:
    for name,path in files.items():
        assert archive.read(name)==path.read_bytes()
print('Verified',release)
