from pathlib import Path
import sys,subprocess as sp,json,wave,hashlib,math
import numpy as np
sys.path.insert(0,str(Path('../../../../tools').resolve()))
from voice_asset import asset_path
out=Path('../../../../out/gpu/lessons/ep01')
voice=Path('../../../../assets/voice/ep01')
script={k:s.split('/') for k,s in (l.split('|') for l in Path('script.txt').read_text('utf8').splitlines())}
def stamp(f):
 ms=round(f/24*1000)
 return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def mixdown():
 out.mkdir(parents=True,exist_ok=True)
 cues=[];speech=[];srt=[];t=0;hashes={}
 rng=np.random.default_rng(87)
 for k,lines in script.items():
  for i,s in enumerate(lines):
   path=asset_path(voice,k,i,s)
   hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
   a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar','24000','-f','s16le','-']),'<i2').astype(float)
   ix=np.flatnonzero(abs(a)>85)
   a=a[max(0,ix[0]-1500):ix[-1]+2100]
   a*=min(2,4020/np.sqrt(np.mean(a*a)))
   l=61 if t==0 else 6 if not i else 2
   n=math.ceil(len(a)/1000)
   h=59 if (k,i) in [('ask',3),('again',1),('batch',1),('direct',0),('stale',3)] else 14 if i==len(lines)-1 else 7
   if k=='return' and i==5:h=65
   cues.append([k,i,s,t,l,n,h])
   srt.append(f'{len(cues)}\n{stamp(t+l-2)} --> {stamp(t+l+n+3)}\n{s}\n')
   w=np.pad(a,(l*1000,(h+n)*1000-len(a)))
   x=np.arange(len(w))/24000
   if k in ('bay','stale','fix','return','frame'):
    w+=np.interp(x,x[::22],rng.normal(0,180,len(x[::22])))*np.minimum(1,np.minimum(x,x[::-1])*3)
   for q,r in {('bay',1):[(.84,1)],('click',3):[(.65,0)],('again',0):[(.76,0)],('cut',4):[(.55,1)],('test',2):[(.55,1)],('fix',0):[(.32,0)],('return',1):[(.55,1)]}.get((k,i),[]):
    j=round((l+n*q)*1000)
    u=x[:min(6100,len(x)-j)]
    w[j:j+len(u)]+=np.exp(-u*29)*(2400*np.sin(u*(840 if r else 1620))+rng.normal(0,2300 if r else 990,len(u)))
   speech.append((28200*np.tanh(w/28200)).astype('<i2'))
   t+=l+n+h
 with wave.open(str(out/'EP01.wav'),'wb') as f:
  f.setparams((1,2,24000,0,'NONE',''));f.writeframes(np.concatenate(speech).tobytes())
 (out/'EP01.srt').write_text('\n'.join(srt),'utf8')
 Path('timeline.json').write_text(json.dumps(cues,ensure_ascii=False).replace('], [','],\n['),'utf8')
 Path('voices.json').write_text(json.dumps(hashes,indent=1))
 print(t,t/24,len(cues))
if __name__=='__main__':mixdown()
