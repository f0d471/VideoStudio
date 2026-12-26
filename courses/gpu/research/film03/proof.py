"""Whole-record, displayed-state and dependency regressions."""
from make import *
from dock import Q,state
from lab import path
from space import matrix,project,direction,origin
from qa import check
def controls():
 for i in range(6):
  for u in [0,.2,.73,1]:
   items,e,v=state(i,u)
   for a,x,y in items:
    if a==e['x'] and not e['push']:assert (x,y)==(89,111)
    if i==3:assert v==0
    if v==1 and a in e['q']:assert x==280-80*e['q'].index(a)
 assert state(4,1)[0]==[(1,399,147),(2,280,147),(3,89,111)]
 assert state(4,1,1)[0]==[(1,399,147),(2,280,147),(3,200,147)]
 o=np.array(origin);v=np.array(direction)
 assert project(matrix(o,o+v*3.75,1.65),o+3.75*v)==(960,456)
 assert path[-2:]==[(3.5,(4,4,2)),(3.75,(4,3,2))]
 for s in (0,1):
  txt=Path(['base.vcd','swap.vcd'][s]).read_text()
  symbols={a.split()[4]:a.split()[3] for a in txt.split('$scope module dut')[0].splitlines() if a.startswith('$var')}
  vals={};snap={};now=0
  for line in txt.splitlines():
   if line.startswith('#'):snap[now]=vals.copy();now=int(line[1:])
   elif line.startswith(('1','0')):vals[line[1:]]=int(line[0])
   elif line.startswith('b') and 'x' not in line:
    b,key=line.split();vals[key]=int(b[1:],2)
  for i,e in enumerate(Q[2,s]):
   pre=snap[10+i*10];post=snap[15+i*10]
   for f,key in [('take','push'),('give','pop'),('accept','ready'),('tag','x'),('ready','y')]:
    assert pre[symbols[f]]==e[key]
   assert post[symbols['count']]==len(e['q'])
 print('410 VCD pre/post pairs; transfer ownership, ray projection and hits OK')
def regression():
 import tempfile
 from space import world
 from dock import dock
 def h(im):return hashlib.sha256(im.tobytes()).hexdigest()
 a=world(0)
 assert h(world(1))!=h(a)==h(world(0))
 original=dock(3,.2)
 changed=original.copy()
 caption(original,'第四拍，装卸机准备取走甲。')
 caption(changed,'第四拍，甲离开。')
 assert h(changed)!=h(original) and h(original.crop((0,0,1920,912)))==h(changed.crop((0,0,1920,912)))
 assert h(dock(4,1))!=h(dock(3,1))
 # simulate a truncated staging file without touching deliveries
 with tempfile.TemporaryDirectory(dir=out) as root:
  root=Path(root);target=root/'release.mp4';partial=root/'release.partial.mp4'
  src=(out/'pixel.mp4').read_bytes();target.write_bytes(src);partial.write_bytes(src[:20])
  try:sdr709.probe(partial)
  except sp.CalledProcessError:pass
  else:raise AssertionError('truncated file accepted')
  assert target.read_bytes()==src
  partial.write_bytes(src);sdr709.probe(partial);partial.replace(target)
  assert target.read_bytes()==src
 print('repeat view, camera change, caption isolation, action, staged recovery OK')
def decoded():
 cues=json.loads((out/'pixel.json').read_text(encoding='utf8'))
 pic=Image.new('RGB',(480*2,270*3))
 for j,c in enumerate(cues):
  f=c[4]+round(c[5]*.86)
  a=frame('pixel',c,f)
  raw=sp.check_output(['ffmpeg','-v','error','-ss',str((c[3]+f)/24),'-i',str(out/'pixel.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
  b=Image.frombytes('RGB',a.size,raw)
  for x,y in [(50,50),(350,323),(1120,580),(850,543)]:
   zone=(x-45,y-45,x+45,y+45)
   assert np.mean(abs(np.asarray(a.crop(zone),float)-np.asarray(b.crop(zone),float)))<10
  pic.paste(b.resize((480,270)),(480*(j%2),270*(j//2)))
 pic.save(out/'cycle.jpg',quality=95)
 for group in [('pixel','factory','plain','signal','hybrid'),('cut','flight')]:
  assert len(set(hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',str(out/(k+'.mp4')),'-map','0:a','-c','copy','-f','adts','-'])).hexdigest() for k in group))==1
 print('sampled decoded patches and identical AAC streams OK')
if __name__=='__main__':controls();regression();decoded()
