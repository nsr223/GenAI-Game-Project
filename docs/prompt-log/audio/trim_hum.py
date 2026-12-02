"""Trim each Bark take to its first continuous sound (ends at 0.5 s of quiet), max 3 s; measure voiced time and pitch glide.
Usage: python trim_hum.py DIR   (reads *_raw.wav, rewrites <take>.wav and updates <take>.json)"""
import numpy as np, soundfile as sf, glob, json, sys, os
os.chdir(sys.argv[1])
for f in sorted(glob.glob("*_raw.wav")):
    x, sr = sf.read(f); w = int(0.03*sr); loud=[]; voiced=[]; f0=[]
    for i in range(0, len(x)-w, w):
        seg=x[i:i+w]; r=20*np.log10(np.sqrt(np.mean(seg**2))+1e-9)
        ac=np.correlate(seg,seg,"full")[w-1:]; lo,hi=int(sr/400),int(sr/70); lag=lo+int(np.argmax(ac[lo:hi]))
        v=ac[0]>0 and ac[lag]/ac[0]>0.6 and r>-40
        loud.append(r>-45); voiced.append(v); f0.append(sr/lag if v else np.nan)
    idx=np.flatnonzero(loud)
    if not len(idx): continue
    a=idx[0]; b=a; gap=0
    for k in range(a, len(loud)):
        if loud[k]: b=k; gap=0
        else:
            gap+=1
            if gap*w/sr>=0.5: break
    s=max(0,a*w/sr-0.1); e=min(len(x)/sr,(b+1)*w/sr+0.15, s+3.0)
    vs=sum(voiced[a:b+1])*w/sr
    fz=np.array([q for q in f0[a:b+1] if q==q]); glide=0.0
    if len(fz)>3:
        med=np.median(fz); fz=np.where(fz>med*1.6,fz/2,np.where(fz<med/1.6,fz*2,fz))
        glide=float((np.percentile(fz,90)-np.percentile(fz,10))/np.median(fz))
    sf.write(f.replace("_raw",""), x[int(s*sr):int(e*sr)], sr)
    j=f.replace("_raw.wav",".json"); m=json.load(open(j))
    m.update(kept=[round(s,2),round(e,2)], voiced_s=round(vs,2), glide=round(glide,3), shortlisted=bool(vs>=0.3 and glide>=0.15))
    json.dump(m,open(j,"w"),indent=1)
    print(f"{m['take']:11s} {m['preset']:16s} {m['prompt']:22s} len {e-s:4.2f}s voiced {vs:4.2f}s glide {glide:4.2f} {'SHORTLIST' if m['shortlisted'] else ''}")
