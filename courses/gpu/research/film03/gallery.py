from space import *
from dock import dock
from make import sdr709
import sys,time,subprocess as sp,wave
def cover(im,q=0):
 top=im.crop((148+round(74*q),0,1768+round(74*q),912))
 return top.resize((1920,1080),Image.Resampling.BICUBIC)
def array(t):
 a=[]
 a.append(block(4,-.33,2,260,.3,260,'#142339'))
 for j in range(8):
  for i in range(8):
   x=i-3.5;z=j-3.5
   r=math.hypot(x,z)
   lift=ease((t-r*.035)*4)-ease((t-.54-r*.035)*4)
   h=.48+lift*(2.2-r*.32)
   a.append(block(x+4,h*.5,z+2,.93,h,.93,'#20485d'))
   a.append(block(x+4,h+.03,z+2,.93,.085,.93,'#ef844a' if (i+j)%4==0 else '#c1e6cb'))
   for k in [-.29,0,.29]:
    a.append(block(x+4,h+.085,z+2+k,.7,.035,.12,'#825141' if (i+j)%4==0 else '#679fa2'))
 theta=t*1.19+.26
 return cover(engine().render(a,[4-10*cos(theta),6+6*t,2+10*sin(theta)],[4,1,2],1.87+.70*t,3)[0])
def basisfilm(t):
 im=canvas('#081932');d=ImageDraw.Draw(im)
 q=ease((t-.12)/.72)
 def pt(x,y):return 960+132*(x+q*y),540-132*(y-q*x*.5)
 for j in range(-15,16):
  for a,b in [(pt(j,-18),pt(j,18)),(pt(-18,j),pt(18,j))]:d.line((a,b),'#254865',3)
 for a,b,col in [(1,0,'#45dbc6'),(0,1,'#ffbc4b'),(2,1,white)]:
  if a==2:d.line((pt(2,0),pt(2,1),pt(0,1)),grey,4)
  arrow(d,*pt(0,0),*pt(a,b),col,9)
  if a<2:
   x,y=pt(a,b)
   label(im,x+(185 if a else -188),y+(105 if a else -94),f'({a+q*b:.2f}, {b-q*a*.5:.2f})',34,col,2)
 return im
def plate(name,t):
 if name=='mill':return array(t)
 if name=='basis':return basisfilm(t)
 if name=='night':
  i=min(5,int(t*6));return cover(dock(i,t*6-i,8*t),.7-1.4*t)
 if name=='paint':
  im=canvas()
  for j in range(2):
   a=world(.28+.55*t,style=2 if not j else 1,show=False)
   im.paste(a.crop((480,0,1440,912)),(j*960,0))
   label(im,480+960*j,991,['屏幕坐标','物体坐标'][j],46)
  return im
 # drift from the river up to a clear view across the canyon
 p=V(origin);aim=V(direction);u=ease(t)
 eye=(1-u)*V([-4,2.2,-.25])+u*V([3,11,10])+V([0,2.5,0])*sin(pi*u)
 return cover(engine().render(valley(),eye,[4.5,3.8,2.5],1.55+.27*cos(t*pi),1,'art')[0])
def make(name,frames):
 v=out/(name+'.mp4');tmp=v.with_suffix('.partial.mp4')
 rng=np.random.default_rng(92)
 n=frames*1000
 # water and machinery, no score
 y=np.arange(n)/24000
 freq=31 if name in ('river','paint') else 10
 f=np.interp(np.arange(n),np.arange(0,n,freq),rng.normal(0,1,len(range(0,n,freq))))
 f*=500+200*np.sin(2*y)
 if name=='night':
  for t in (.52,1.52,4.52,5.52):
   x=np.maximum(y-frames*t/144,0)
   f+=np.sin(x*610)*np.exp(-x*22)*6500
 if name=='basis':f*=.15
 a=out/(name+'.wav')
 with wave.open(str(a),'wb') as w:
  w.setparams((1,2,24000,0,'NONE',''));w.writeframes((f*np.minimum(1,np.minimum(y,y[::-1])*3)).astype('<i2').tobytes())
 tic=time.perf_counter()
 with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',str(a),*sdr709.output_args(''),'-c:v','h264_nvenc','-qp','16','-c:a','aac','-movflags','+faststart',str(tmp)],stdin=sp.PIPE) as proc:
  for i in range(frames):
   im=plate(name,i/(frames-1));proc.stdin.write(im.tobytes())
   if i==frames//2:im.save(out/(name+'.jpg'),quality=96)
 if proc.returncode:raise RuntimeError
 sdr709.probe(tmp);tmp.replace(v)
 print(name,time.perf_counter()-tic,flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:make(name,288 if name in ('river','night') else 168)
