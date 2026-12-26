from compute import *
from score import out,sp
import sdr709,time,os
cues=json.loads(Path('timeline.json').read_text('utf8'))
def frame(c,t,cap=True):
 k,i,s,*_=c
 im=draw(k,i,t) or teach(k,i,t)
 if cap:text(im,960,989,s,51,'#10191f',0,1752)
 return im
def cover():
 im=canvas('#10354b')
 text(im,960,442,'计算任务与处理器',123,white)
 text(im,960,637,'GPU 体系结构     01',49,'#91ded9')
 return im
def board():
 for a in range(0,len(cues),40):
  b=Image.new('RGB',(1600,1800),ink)
  for j,c in enumerate(cues[a:a+40]):
   im=frame(c,.81)
   b.paste(im.resize((320,180)),(j%5*320,j//5*180))
  b.crop((0,0,1600,180*math.ceil(len(cues[a:a+40])/5))).save(out/f'b{a}.jpg',quality=92)
def renderfilm(draft):
 start=time.time()
 name='animatic' if draft else 'EP01'
 tmp=out/(name+'.partial.mp4')
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s','640x360' if draft else '1920x1080','-r','24','-pix_fmt','rgb24','-i','-','-i',str(out/'EP01.wav'),*sdr709.output_args(''),'-c:v','h264_nvenc','-preset','p4','-rc','constqp','-qp','18','-bf','2','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for cue in cues:
   k,i,s,base,l,n,h=cue
   if i==0:print(k,base,round(time.time()-start,1),flush=True)
   prev=None
   for f in range(l+n+h):
    t=min(1,max(0,(f-l)/n))
    a=l-2<=f<l+n+3
    intro=not base and f<53
    if draft:t=round(t*3)/3
    elif k in ['bay','stale','fix','return'] or (k,i) in [('layers',1),('cut',0),('flag',1),('test',0)]:pass
    elif k in ['rate','apply','device','guide','photo','batch','click','cut','test','again']:t=round(t*60)/60
    else:t=.5
    key=t,a,intro
    if key!=prev:
     im=cover() if intro else frame(cue,t,a)
     if draft:im=im.resize((640,360),Image.Resampling.BILINEAR)
     data=im.tobytes();prev=key
    p.stdin.write(data)
 finally:
  p.stdin.close();rc=p.wait()
 if rc:raise RuntimeError(rc)
 sdr709.probe(tmp)
 os.replace(tmp,out/(name+'.mp4'))
 print(name,time.time()-start)
if __name__=='__main__':
 if sys.argv[1]=='board':board()
 else:renderfilm(sys.argv[1]=='draft')
