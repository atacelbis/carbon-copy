"""Render each in-game arrangement once and make the radio sampler with FFmpeg."""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64, shutil, subprocess, wave
from playwright.sync_api import sync_playwright

RENDER = """async id=>{
 const song=radio[id],unit=30/song.bpm,rate=24000
 const context=new OfflineAudioContext(1,Math.round(rate*(song.notes.length*unit+1)),rate)
 const buffers=makeBank(context)
 song.notes.forEach((_,i)=>phrase(context,context.destination,buffers,song,i,i*unit))
 const track=(await context.startRendering()).getChannelData(0)
 let out='',peak=0
 for(const x of track){
  peak=Math.max(peak,Math.abs(x))
  const n=Math.round(x*32767)
  out+=String.fromCharCode(n&255,n>>8&255)
 }
 return {peak,name:song.name,pcm:btoa(out)}
}"""

if __name__=='__main__':
    dest=Path('downloads/Meridian-Radio.mp3')
    with sync_playwright() as p, TemporaryDirectory() as tmp:
        b=p.chromium.launch(executable_path=shutil.which('chromium'))
        pg=b.new_page()
        pg.set_content(Path('Carbon-Copy.html').read_text(encoding='utf8'))
        pg.wait_for_function('ready')
        path=Path(tmp)/'radio.wav'
        with wave.open(str(path),'wb') as out:
            out.setparams((1,2,24000,0,'NONE','NONE'))
            for id in ['title','opening','lobby','car','office','management','late']:
                sample=pg.evaluate(RENDER,id)
                print(sample['name'],round(sample['peak'],3))
                assert .12<sample['peak']<1
                audio=base64.b64decode(sample['pcm'])
                out.writeframes(audio)
                single={'title':'Meridian-Plaza','opening':'No-One-at-the-Desk'}.get(id)
                if single:
                    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','-',
                                    '-b:a','96k','-metadata','title='+sample['name'],'-metadata','album=Carbon Copy',
                                    'downloads/'+single+'.mp3'],input=audio,check=True)
        b.close()
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(path),'-b:a','96k',
                        '-metadata','title=Meridian Radio','-metadata','album=Carbon Copy',str(dest)],check=True)
