from make import *
import re
arts=['night','mill','basis','river','paint']
def timecode(f):
 m=round(f*1000/24);return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
def check(name):
 v=out/(name+'.mp4')
 profile=sdr709.probe(v)
 a,b=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(v)]))['streams'][:2]
 count=int(a['nb_frames'])
 assert (a['width'],a['height'],a['r_frame_rate'],b['codec_name'])==(1920,1080,'24/1','aac')
 assert abs(float(b['duration'])-count/24)<.045
 if name in films:
  cues=json.loads((out/(name+'.json')).read_text(encoding='utf8'))
  assert [c[2] for c in cues]==[s for k in films[name] for s in scripts[k].split('/')]
  pos=0;sub=[]
  for j,(k,i,s,at,l,n,h) in enumerate(cues):
   assert pos==at
   sub.append(f'{j+1}\n{timecode(at+l-2)} --> {timecode(at+l+n+3)}\n{s}\n')
   pos+=l+n+h
  assert pos==count
  (out/(name+'.srt')).write_text('\n'.join(sub),encoding='utf8')
 result=sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(v),'-vf','blackdetect=d=0.04:pic_th=0.99:pix_th=0.035','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
 log=result.stderr.decode(errors='replace')
 assert 'black_start:' not in log
 lufs=float(re.findall(r'I:\s+([-\d.]+) LUFS',log)[-1])
 peak=float(re.findall(r'Peak:\s+([-\d.]+) dBFS',log)[-1])
 print(name,count,round(count/24,2),lufs,peak,flush=True)
 return dict(frames=count,sec=count/24,audio=float(b['duration']),LUFS=lufs,dBTP=peak,profile=profile,sha256=hashlib.sha256(v.read_bytes()).hexdigest())
def still(name,sec):
 f=out/(name+'.jpg')
 sp.run(['ffmpeg','-v','error','-y','-ss',str(sec),'-i',str(out/(name+'.mp4')),'-frames:v','1','-q:v','2',str(f)],check=True)
 return Image.open(f).resize((412,232))
if __name__=='__main__':
 names=list(films)+arts
 qc={k:check(k) for k in names}
 (out/'qc.json').write_text(json.dumps(qc,indent=1))
 pic=Image.new('RGB',(412*4,232*5),ink)
 for j,k in enumerate(names):
  key=23 if k=='FIFO' else 12 if k=='Grid' else 34 if k=='Sum' else qc[k]['sec']*.5
  pic.paste(still(k,key),(412*(j%4),232*(j//4)))
 pic.save(out/'review.jpg',quality=92)
