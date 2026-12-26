"""Mux seek points without re-encoding. Check the decoded caption region and voice."""
from score import *
import sdr709
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path("../../research/film03").resolve()))
from common import label,font
from voice_asset import asset_path
chapters=dict(bay='计算任务与处理器',layers='输入、状态与输出',stale='表面与绘制清单',flag='表面标记',chain='地图、表面与像素',cpu='CPU 与 GPU',host='计算参数与任务提交',device='工作编号与计算程序',read='结果读回',guide='串行执行与总吞吐量',photo='处理器分工',apply='亮度统计与数据依赖',return_='计算任务的选择')
cues=json.loads(Path('timeline.json').read_text('utf8'))
total=sum(sum(c[4:]) for c in cues)
def mux():
 ch=[(b,chapters[k if k!='return' else 'return_']) for k,i,s,b,*_ in cues if not i and (k in chapters or k=='return')]
 meta=';FFMETADATA1\ntitle=计算任务与处理器\n'
 for (a,n), (b,_) in zip(ch,ch[1:]+[(total,'')]):
  meta+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={n}\n'
 (out/'chapters.txt').write_text(meta,'utf8')
 sp.run(['ffmpeg','-v','error','-y','-i',str(out/'EP01.mp4'),'-i',str(out/'chapters.txt'),'-map','0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(out/'EP01-review.mp4')],check=True)
def audioqa(movie):
 v=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(movie),'-vn','-ar','24000','-ac','1','-f','s16le','-']),'<i2')
 raw=np.frombuffer(wave.open(str(out/'EP01.wav'),'rb').readframes(total*1000),'<i2')
 assert len(raw)==total*1000 and abs(len(v)-len(raw))<1025
 hashes=json.loads(Path('voices.json').read_text())
 cors=[]
 for k,i,s,b,l,n,h in cues:
  p=asset_path(voice,k,i,s)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[p.name]
  a=(b+l)*1000;z=a+n*1000
  cors.append(float(np.corrcoef(raw[a:z],v[a:z])[0,1]))
 assert min(cors)>.95,min(cors)
 return min(cors)
def videoqa(movie):
 cmd=['ffmpeg','-v','error','-xerror','-i',str(movie),'-an','-filter_complex','[0:v]split[a][b];[a]crop=1920:144:0:924,scale=480:36[c];[b]crop=1920:912:0:0,scale=480:30[d];[c][d]vstack,format=gray','-f','rawvideo','-']
 p=sp.Popen(cmd,stdout=sp.PIPE)
 err=[];mins=[];ref=Image.new('RGB',(1920,144),'#f3f6f1')
 blank=np.asarray(ref.convert('L').resize((480,36))).astype(float)
 srt=(out/'EP01.srt').read_text('utf8')
 for k,i,s,b,l,n,h in cues:
  assert script[k][i]==s and f'{stamp(b+l-2)} --> {stamp(b+l+n+3)}\n{s}' in srt
  im=ref.copy()
  label(im,960,65,s,51,'#10191f',0,1752)
  target=np.asarray(im.convert('L').resize((480,36))).astype(float)
  for f in range(l+n+h):
   data=np.frombuffer(p.stdout.read(480*66),np.uint8).reshape(66,480)
   if k=='bay' and i==0 and f<53:continue
   expected=target if l-2<=f<l+n+3 else blank
   delta=data[:36]-expected
   err.append((float(np.sqrt(np.mean(delta*delta))),b+f))
   mins.append((float(data[36:].std()),b+f))
 assert not p.stdout.read(1) and p.wait()==0
 print(max(err),min(mins))
 assert max(err)[0]<13 and min(mins)[0]>3
 return dict(worst_caption_rms=max(err),min_picture_std=min(mins))
if __name__=='__main__':
 mux()
 movie=out/'EP01-review.mp4'
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(movie)]))
 v,a=info['streams'][:2]
 assert int(v['nb_frames'])==total and (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'24/1')
 assert len(info['chapters'])==len(chapters) and abs(float(a['duration'])-total/24)<.05
 report=dict(video=sdr709.probe(movie),frames=total,seconds=total/24,audio_seconds=float(a['duration']),chapters=len(chapters),sentences=len(cues),sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),min_audio_correlation=audioqa(movie))
 print(report,flush=True)
 report.update(videoqa(movie))
 Path('delivery.json').write_text(json.dumps(report,indent=2))
