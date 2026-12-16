"""Optional offline regeneration of the bundled fictional wire recordings."""
from pathlib import Path
from casebook import voices
import subprocess
Path('wire').mkdir(exist_ok=True)
for number,(speaker,line) in voices.items():
 Path('wire/script.txt').write_text(line)
 subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',f'flite=textfile=wire/script.txt:voice={speaker}',
                 '-af','highpass=f=360,lowpass=f=2850,acompressor=threshold=0.06:ratio=3,volume=2.0,aecho=0.9:0.8:54:0.14',
                 '-ar','16000','-b:a','40k',f'wire/{number}.mp3'],check=True)
Path('wire/script.txt').unlink()
