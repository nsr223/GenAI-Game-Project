import glob, os, subprocess
from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8')
for f in sorted(glob.glob('/tmp/tts/raw/*.mp3')):
    import numpy as np; pcm=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout; segs,_=m.transcribe(np.frombuffer(pcm,np.int16).astype(np.float32)/32768)
    txt=" ".join(s.text.strip() for s in segs)
    dur=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip()
    vol=subprocess.run(["ffmpeg","-i",f,"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    mean=[l for l in vol.splitlines() if "mean_volume" in l][0].split(":")[1].strip()
    mx=[l for l in vol.splitlines() if "max_volume" in l][0].split(":")[1].strip()
    print(os.path.basename(f), dur[:5], mean, mx, "|", txt)
