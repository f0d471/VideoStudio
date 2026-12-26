import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/"tools"))
from voice_asset import asset_path
from common import *
import subprocess as sp,numpy as np,hashlib,wave
scripts=dict(line.split('|') for line in Path('script.txt').read_text(encoding='utf8').splitlines())
def between(a,b):
 keys=list(scripts);return keys[keys.index(a):keys.index(b)+1]
films={'FIFO':between('port','end'),'Grid':between('isle','summit'),'Sum':between('eight','total')}
titles=dict(FIFO='FIFO 与背压',Grid='射线与网格遍历',Sum='并行归约')
for j in ['pixel','factory','plain','signal','hybrid']:films[j]=['run']
for j in between('definition','predict'):films[j]=[j,'reveal']
for j in ['flight','cut']:films[j]=['outside']
@cache()
def get(k,i,s):
 f=asset_path('../../../../assets/voice/round3',k,i,s)
 a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-f','s16le','-ar','24000','-ac','1','-']),dtype='<i2').astype(float)
 idx=np.where(abs(a)>100)[0];a=a[max(0,idx[0]-1600):idx[-1]+1900]
 return a
def score(name):
 cues=[];audio=[];t=0
 for k in films[name]:
  for i,s in enumerate(scripts[k].split('/')):
   a=get(k,i,s)
   lead=58 if not t and name in titles else 6 if not i else 2
   tail=42 if (k,i) in [('run',3),('corner',0),('three',0),('wrap',3),('faces',0),('eight',2)] or k=='predict' else 9
   if k==films[name][-1] and i==scripts[k].count('/'):tail=35
   n=math.ceil(len(a)/1000)
   cues.append([k,i,s,t,lead,n,tail])
   audio.append(np.pad(a,(lead*1000,(n+tail)*1000-len(a))))
   t+=lead+n+tail
 v=np.concatenate(audio);v*=3900/np.sqrt(np.mean(v*v))
 rng=np.random.default_rng(93)
 for k,i,s,start,l,n,h in cues:
  if k in ['run','port','isle','outside','summit','end']:
   a=start*1000;b=(start+l+n+h)*1000
   v[a:b]+=np.interp(np.arange(b-a),np.arange(0,b-a,32),rng.normal(0,90,(b-a+31)//32))*np.minimum(1,np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/4000)
  for mark in marks(k,i):
   a=(start+l+int(n*mark))*1000
   x=np.arange(min(5400,len(v)-a))/24000
   v[a:a+len(x)]+=np.exp(-x*27)*(2300*np.sin(x*710)+rng.normal(0,1550,len(x))*np.exp(-x*50))
 with wave.open(str(out/(name+'.wav')),'wb') as w:
  w.setparams((1,2,24000,0,'NONE',''));w.writeframes((26000*np.tanh(v/26000)).astype('<i2').tobytes())
 (out/(name+'.json')).write_text(json.dumps(cues,ensure_ascii=False),encoding='utf8')
 return cues
def marks(k,i):
 if k=='run' and i not in [2,3]:return [.52]
 if k=='swap' and i==2:return [.52]
 if k in ['faces','corner'] and i==2:return [.5]
 if k=='hit' and i==2:return [.45]
 return []
