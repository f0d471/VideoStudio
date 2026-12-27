import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/"tools"))
from voice_asset import asset_path
import numpy as np, pathlib,hashlib,subprocess,json,wave,re
from pathlib import Path
root=Path('../../../../out/gpu/research/round2')
rate=24000
rng=np.random.default_rng(27)
data=[];frames=0;timeline={};sub=[]
def stamp(n):
 ms=round(n*1000/24)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
for line in Path('script.txt').read_text(encoding='utf8').splitlines():
 key,text=line.split('|')
 first=frames;parts=[]
 for i,s in enumerate(text.split('/')):
  f=asset_path('../../../../assets/voice/round2',key,i,s)
  a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','s16le','-ar','24000','-ac','1','-']),dtype=np.int16).astype(float)
  idx=np.where(abs(a)>100)[0];a=a[max(0,idx[0]-1800):idx[-1]+2000]
  start=frames
  lead=(72 if key=='home' else 13 if key in ['point','linear','batch','thread','rtl','shape','return'] else 5) if i==0 else 1
  tail= (84 if key=='end' else 15 if key in ['sum','order','stride','bench','depth','hold'] else 9) if i==text.count('/') else 5
  n=(len(a)+999)//1000
  data.append(np.pad(a,(lead*1000,(n+tail)*1000-len(a))))
  frames+=lead+n+tail
  parts.append([start-first,frames-first,s,lead,n])
  sub.append(f'{len(sub)+1}\n{stamp(start+lead)} --> {stamp(frames-tail+2)}\n{s}\n')
 timeline[key]=dict(start=first,n=frames-first,parts=parts)
 print(key,frames,flush=True)
(root/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False),encoding='utf8')
(root/'film.srt').write_text('\n'.join(sub),encoding='utf8')
v=np.concatenate(data);v*=4400/np.sqrt(np.mean(v**2)); v=26000*np.tanh(v/26000)
def save(name,a):
 with wave.open(str(root/(name+'.wav')),'wb') as w:
  w.setparams((1,2,rate,0,'NONE',''));w.writeframes(a.astype('<i2').tobytes())
save('dry',v[:timeline['wide']['start']*1000])
for k,t in timeline.items():
 offset=t['start']*1000;size=t['n']*1000
 x=np.arange(size)/rate
 if k in ['home','wide','top','back','end','camera']:
  # filtered airflow and fine water hiss
  z=np.interp(np.arange(size),np.arange(0,size,68),rng.normal(size=(size+67)//68))
  z+=rng.normal(0,.145,size)
  v[offset:offset+size]+=z*(150+50*np.sin(x*1.6))*np.minimum(1,np.minimum(x,x[-1]-x)*2)
 if k in ['units','matrix','edge','hold','return','thread','reuse','four','array','sector','order','end']:
  for a,b,s,l,n in t['parts'][:2]:
   start=offset+(a+l)*1000
   y=x[:6000]
   v[start:start+6000]+=1000*np.exp(-36*y)*(np.sin(1650*y)+.52*np.sin(3721*y)+.24*rng.normal(size=len(y)))
save('mix',v)
print(frames/24)
