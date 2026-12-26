from audio import *
import sys,time,os
sys.path.insert(0,str(Path('../../../../tools').resolve()))
import sdr709
def draw(k,i,t,name):
 if k in films['Sum']:
  import tree
  return tree.draw(k,i,t)
 if k in films['Grid']:
  import grid
  return grid.draw(k,i,t,name)
 import fifo
 return fifo.draw(k,i,t,name)
def intro(name,t):
 im=canvas(ink);label(im,960,480,titles[name],116,white)
 return im
def frame(name,cue,f):
 k,i,s,start,l,n,h=cue
 if start==0 and f<l-6 and name in titles:return intro(name,f/l)
 im=draw(k,i,max(0,min(1,(f-l)/n)),name)
 if l-2<=f<l+n+3:caption(im,s)
 return im
def sheet(name,cues):
 im=Image.new('RGB',(1440,162*((len(cues)+4)//5)),ink)
 for j,c in enumerate(cues):
  a=frame(name,c,c[4]+round(c[5]*.72))
  im.paste(a.resize((288,162)),(288*(j%5),162*(j//5)))
 im.save(out/(name+'-board.jpg'),quality=91)
def render(name,cues,quick=False):
 start=time.perf_counter()
 tmp=out/(name+'.partial.mp4')
 target=out/(name+('-draft' if quick else '')+'.mp4')
 size='640x360' if quick else '1920x1080'
 enc=['-c:v','h264_nvenc','-preset','p4','-rc','constqp','-qp','17','-bf','2']
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s',size,'-r','24','-pix_fmt','rgb24','-i','-','-i',str(out/(name+'.wav')),*sdr709.output_args(''),*enc,'-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for cue in cues:
   k,i,s,base,l,n,h=cue
   if not i:print(name,k,round(time.perf_counter()-start,2),flush=True)
   for f in range(l+n+h):
    if not quick or f%12==0:
     a=frame(name,cue,f)
     if quick:a=a.resize((640,360),0)
     data=a.tobytes()
    proc.stdin.write(data)
 finally:
  proc.stdin.close();ret=proc.wait()
 if ret:raise RuntimeError(ret)
 sdr709.probe(tmp)
 os.replace(tmp,target)
 print(target,time.perf_counter()-start)
if __name__=='__main__':
 mode=sys.argv[1]
 for name in sys.argv[2:]:
  cues=score(name)
  sheet(name,cues)
  if mode!='board':render(name,cues,mode=='draft')
