from common import *
from lab import Q
colors=['','#ec623f','#188ba6','#e8a821']
names=' 甲乙丙'
def state(i,t,swap=0):
 e=Q[2,swap][[0,1,2,3,3,4][i]]
 u=0 if i==3 else ease((t-.33)/.38)
 items=[]
 def pos(a,x):return 280-80*a.index(x) if x in a else 89
 for x in sorted(set(e['b']+([e['x']] if e['x'] else []))):
  a=pos(e['b'],x);b=pos(e['q'],x) if x in e['q'] else (89 if a==89 else 399)
  y=147-(1-u if b!=89 else 1)*36 if a==89 else 147
  items.append((x,mix(a,b,u),y))
 return items,e,u
@cache()
def city():
 im=gradient(480,228,[(0,'#22356b'),(43,'#966396'),(87,'#fa8e80'),(127,'#ffe298'),(151,'#f59373'),(228,'#252d59')])
 d=ImageDraw.Draw(im);r=random.Random(78);box=d.rectangle;line=d.line
 for _ in range(89):
  x=r.randrange(479);y=r.randrange(58)
  d.point((x,y),'#ffdac3')
 d.ellipse((308,46,380,118),'#ffebb1')
 for _ in range(35):
  x=r.randrange(490);y=r.randrange(19,105)
  for j in range(5):
   a=x+j*6;h=r.randrange(1,6)
   box((a,y-h,a+r.randrange(8,36),y),'#ec9795' if y>43 else '#926291')
   line((a,y,a+20,y),'#ffc79c')
 for layer,c in enumerate(['#aa6990','#704e78','#393562']):
  for x in range(-10,480,12):
   h=r.randrange(12,57)-layer*9;y=148-h
   box((x,y,x+14,159),c)
   if r.random()<.42:line((x+6,y,x+6,y-r.randrange(6,27)),c)
   for a in range(x+2,x+12,4):
    for b in range(y+3,146,6):
     if r.random()<.3:box((a,b,a+1,b+1),'#f89e76')
 for i in range(850):
  y=r.randrange(160,228);x=r.randrange(480)
  line((x,y,x+r.randrange(2,24),y),r.choice(['#564676','#a56586','#ea8c74'] if abs(x-340)>28 else ['#ffd084','#ffe1a6']))
 for x in [12,145,430]:
  c='#41385b'
  line((x,148,x+13,58,x+22,148),c,4)
  line((x+13,58,x+68,78,x-12,78,x+13,58),c,2)
  line((x+54,78,x+54,104),c)
  box((x+6,76,x+22,87),c)
  for a in range(x, x+65,8):line((a,77,a+4,82,a+8,77),c)
 for x in [-3,126,318,451]:
  box((x,178,x+22,227),'#191f40');box((x+3,190,x+7,227),'#51476a')
  line((x+4,216,x+33,179),'#202141',6)
 box((0,172,479,191),'#151d38')
 for x in range(0,480,14):
  d.ellipse((x,174,x+12,186),'#56516a');d.ellipse((x+3,176,x+9,183),'#24243e')
 line((0,171,480,171),'#ffd9a1',2)
 for x in [168,248]:
  box((x,189,x+64,196),'#1e2b48');box((x+1,189,x+63,190),'#9ff1ec')
 for x in [0,445]:
  box((x,17,x+33,171),'#172440')
  for y in range(23,160,20):
   box((x+4,y,x+28,y+15),'#334365')
   line((x+6,y,x+26,y+15),'#72718b',2)
   line((x+4,y,x+6,y+14),'#f29b69',1)
 box((0,0,479,13),'#121e3b');line((0,14,480,14),'#eb9d6a')
 for x in range(8,477,22):line((x,2,x+17,10,x+22,2),'#3d4662',2)
 return im
def dock(i,t,phase=0):
 im=city().copy();d=ImageDraw.Draw(im)
 items,e,u=state(i,t)
 for j in range(4):
  x=int((240+phase*24+j*13)%450);y=int(35+sin(j*5)*9)
  d.line((x-3,y,x,y+2,x+3,y),'#423554')
 for x,y in [(89,80-(23*u if e['push'] else 0)),(399,116 if e['y'] else 54)]:
  y=int(y)
  for a in [-10,10]:
   d.rectangle((x+a-2,12,x+a+2,y),'#141c34')
   d.line((x+a,12,x+a,y),'#8d9dba')
  d.rectangle((x-28,y-12,x+28,y+1),'#141d3a')
  d.rectangle((x-26,y-10,x+26,y-2),'#dd6c3f')
  for a in range(x-23,x+26,9):d.line((a,y-3,a+4,y-9),'#37273e',3)
  for a in [-1,1]:d.line((x+23*a,y,x+30*a,y+8,x+30*a,y+24,x+25*a,y+26),'#17253b',4)
  d.rectangle((x-3,y-16,x+3,y-13),'#84fff0' if x==89 and e['ready'] or x>200 and e['y'] else '#ff624a')
 for j,x,y in items:
  x=int(x);y=int(y)
  d.rectangle((x-25,y-24,x+25,y+24),'#192340')
  d.rectangle((x-23,y-22,x+23,y+22),colors[j])
  d.line((x-22,y+18,x-22,y-21,x+22,y-21),'#ffe3a3',2)
  for a in [-19,19]:
   d.line((x+a,y-17,x+a,y+18),'#40314a',2)
   for b in [-19,19]:d.point((x+a,y+b),white)
  d.rectangle((x-14,y-14,x+14,y+14),'#16253f')
  d.text((x,y-2),names[j],font=font(20,1),anchor='mm',fill=white)
 im=im.resize((1920,912),0);f=canvas();f.paste(im)
 return f
def plain(i,t):
 im=canvas();d=ImageDraw.Draw(im);items,e,u=state(i,t)
 label(im,960,146,'第 '+str(e['i'])+' 拍',68)
 for x,s in [(350,'发送方'),(960,'队列'),(1596,'接收方')]:label(im,x,318,s,52)
 for x in (200,280):
  d.rounded_rectangle((4*x-141,403,4*x+141,687),22,'#dae5e6',grey,3)
 for x in [504,1300]:arrow(d,x,545,x+120,545,grey)
 for j,x,y in items:ball(im,4*x,545,105,names[j],colors[j])
 label(im,960,800,'拍前条件     '+('允许写入' if e['ready'] else '入口已满')+'      '+('准备取出' if e['y'] else '下游暂停'),46,blue)
 return im
def wave(col,focus=-1):
 im=canvas();d=ImageDraw.Draw(im)
 events=Q[2,0][:5]
 for i,e in enumerate(events):
  x=444+i*273
  if i==col:d.rectangle((x,92,x+270,841),'#fbe5bc')
  label(im,x+135,142,'第 '+str(i+1)+' 拍',42)
  d.line((x+135,205,x+135,831),'#a98860',2)
 for j,(name,key) in enumerate(zip(['入口有数据','入口能接收','写入','取出','拍后占用'],['x','ready','push','pop','q'])):
  y=265+128*j;c=(jade if j>=2 else blue) if focus in [-1,j] else grey
  label(im,235,y,name,46,c)
  last=None
  for i,e in enumerate(events):
   x=444+i*273
   if j==4:label(im,x+135,y,len(e[key]),60,c,2);continue
   v=bool(e[key]);Y=y+32-64*v
   d.line((x,last or Y,x,Y,x+273,Y),c,8);last=Y
   label(im,x+73,y,names[e['x']] if not j else int(v),36,c)
 return im
