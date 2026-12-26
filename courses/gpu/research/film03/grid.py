from space import *
def top(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 x0,y0=139,180;g=178
 mode=k=='ties'
 title={'plan':'俯视图','param':'射线参数','cross':'第一次越界','walk':'网格遍历','ties':['负方向','零分量','同时越界'][i] if mode else ''}[k]
 label(im,570,84,title,53)
 for x in range(5):
  for z in range(4):
   a=x0+x*g;b=y0+z*g
   d.rectangle((a,b,a+g,b+g),'#ffe1a1' if (x,z)==(4,2) and not mode else '#e1eaee' if (x+z)%2 else '#ebeff0',grey,2)
  label(im,x0+(x+.5)*g,143,x,32,grey,2)
 for z in range(4):label(im,91,y0+(z+.5)*g,z,34,grey,2)
 if mode:
  x,z=[(4.5,3.5),(.5,1.5),(.5,.5)][i]
  a,b=[(-4,-2),(4,0),(3,3)][i]
  text=[['向左、向上','x  减小','z  减小'],['平行于横线','x  增大','z  不变'],['只碰角时跳过','x  加一','z  加一']][i]
  u=ease(t*1.3)
 else:
  x,z=.5,.4
  if k=='plan':a=b=0
  else:
   u={'param':(i+ease(t))*.95,'cross':[.5*ease(t),.5,.5][min(i,2)],'walk':[.5,.5+.7*ease(t),1.2+1.3*ease(t),2.5+1.25*ease(t)][min(i,3)]}.get(k,0)
   a,b=1,.5
  text={'plan':['单位网格','x   向右      z   向下','起点   (0.5, 0.4)'],
   'param':['t     从 0 开始','x  =  0.5  +  t','z  =  0.4  +  0.5 t'],
   'cross':['x = 1      0.5 ÷ 1 = 0.5','z = 1      0.6 ÷ 0.5 = 1.2','0.5  <  1.2'],
   'walk':['竖线   0.5 + 1 = 1.5','横线   1.2 < 1.5','间隔   1   和   2','第 4 列   第 2 排']}[k]
  if k=='plan':u=0
  if k=='cross':
   d.line((x0+g,y0,x0+g,y0+4*g),blue,6)
   if i:d.line((x0,y0+g,x0+5*g,y0+g),jade,6)
   d.line((x0+x*g,y0+z*g,x0+1.7*g,y0+g),grey,3)
 X=x0+x*g;Y=y0+z*g;ex=X+a*g*u;ey=Y+b*g*u
 if k!='plan':
  for h in range(101):
   xx=int(x+a*u*h/100+1e-8);zz=int(z+b*u*h/100+1e-8)
   left=x0+xx*g;up=y0+zz*g
   d.rectangle((left+6,up+6,left+g-6,up+g-6),'#f9d28b')
  if u>.04:arrow(d,X,Y,ex,ey,red,7)
 d.ellipse((X-11,Y-11,X+11,Y+11),ink)
 d.ellipse((ex-10,ey-10,ex+10,ey+10),red)
 for j,s in enumerate(text):
  if mode or j<=i:label(im,1470,270+130*j,s,50,blue if j==i or mode else ink,1,790)
 if k in ('param','walk','cross'):label(im,1470,815,f't = {u:.2f}',55,red,2)
 return im
def height(i,t):
 im=canvas();d=ImageDraw.Draw(im)
 label(im,960,119,'高度与射线参数',62)
 for y in range(1,7):
  h=838-y*100
  d.line((158,h,1112,h),'#c9d6d9',3)
  label(im,104,h,y,34,grey)
 d.rectangle((790,438,995,538),gold,ink,3)
 d.rectangle((790,538,995,738),'#b4b2ba',ink,3)
 p=ease((i+t)/3)
 arrow(d,200,258,200+675*p,258+180*p,blue,8)
 label(im,235,207,'5.8',42)
 for j,s in enumerate(['y   高度','y  =  5.8 − 0.48 t','t  =  1.8 ÷ 0.48  =  3.75','x  =  4.25     z  =  2.275']):
  if i>=j:label(im,1465,289+132*j,s,49,red if i==j else ink,1,762)
 return im
def cube(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 center=k=='faces'
 label(im,960,114,'暴露面',66)
 def point(x,y,z):return 572+(x-z)*132,578+(x+z)*60-y*132
 deleted=i>2 or i==2 and t>=.5 if center else i==2 or i==1 and t>.5
 target=(1,2,1) if center else (2,2,2)
 for x,y,z in sorted(itertools.product(range(3),repeat=3),key=sum):
  if (x,y,z)==target and deleted:continue
  for j,v in enumerate([(1,0,0),(0,0,1),(0,1,0)]):
   p=V([x,y,z]);n=p+v
   if max(n)<3 and not (deleted and tuple(n)==target):continue
   a,b=[V(w) for w in [(1,0,0),(0,1,0),(0,0,1)] if w!=v]
   poly=[point(*q) for q in [n,n+a,n+a+b,n+b]]
   c=gold if tuple(p)==target else jade if tuple(n)==target else ['#80a1b7','#536d89','#d2e3e9'][j]
   d.polygon(poly,c,ink,3)
 desc=['3 × 3 × 3','6 × 9 = 54','54 − 1 + 5','58'] if center else ['角块','54 − 3 + 3 = 54','更新相邻面']
 for j,s in enumerate(desc):
  if j<=i:label(im,1450,270+141*j,s,66,red if i==j else ink)
 if center and deleted:
  for a,b in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]:
   l=1450+a*66;h=808+b*66
   d.rectangle((l-30,h-30,l+30,h+30),jade)
   label(im,l,h,'底' if not a and not b else '壁',30,white)
 return im
import itertools
def draw(k,i,t,name):
 if k in ('mask','timer','transfer'):return perf(k,i,t)
 if k in ('plan','param','walk','cross','ties'):return top(k,i,t)
 if k=='height':return height(i,t)
 if k in ('faces','corner'):return cube(k,i,t)
 if k=='isle':return world(.38*(1-ease(t)) if i==0 else 0)
 if k=='outside':
  a=(int(t>.5) if name=='cut' else t) if not i else 1
  dist=[3.75,3.75*ease(t),[1.5,3.5,3.75][min(2,int(t*3))],path[min(7,int(t*8))][0]][i]
  return world(a,dist=dist)
 if k=='hit':
  j=min(6,int(t*7)) if not i else 6 if i==1 or t<.45 else 7
  u,(x,y,z)=path[j];im=world(1,dist=u)
  label(im,431,781,f't = {u:g}    ({x}, {y}, {z})',46,ink,2)
  return im
 return world(1-ease(t) if not i else 0,remove=i==1 and t>.42,show=not i or t<.42)
def perf(k,i,t):
 import statistics
 im=canvas();d=ImageDraw.Draw(im)
 if k=='mask':
  label(im,960,138,'可见面记录',64)
  for j,s in enumerate(['左','右','下','上','后','前']):
   x=445+206*j
   label(im,x,324,s,49)
   ball(im,x,485,73,int(j==3),jade if j==3 else grey)
  label(im,960,675,'顶面中央的方砖    只有上表面露在外面',43)
  if i==2:label(im,960,834,'全量扫描                局部更新',48,blue)
 elif k=='timer':
  results=json.loads(Path('mesh.json').read_text())['(64, (32, 63, 32))']
  label(im,960,111,'Intel 核显     64 × 64 × 64',58)
  label(im,960,225,'每种方案 11 次测量的中位数',38,grey)
  if not i:
   label(im,960,475,'262 144 格',96,ink)
   label(im,960,673,'删除位置    (32, 63, 32)',55,blue)
  for j in range(i):
   y=327+j*302
   label(im,960,y,['GPU 计时','提交至整表读回'][j],46)
   for h in range(2):
    v=statistics.median(r[j+1] for r in results if r[0]==h)/1000
    label(im,316,y+92+93*h,['全量','局部'][h],42)
    x=473+v/3200*1070*ease(t*3 if j==i-1 else 1)
    d.rectangle((473,y+68+h*93,x,y+118+h*93),blue if not h else jade)
    label(im,x+165,y+93+h*93,f'{v:.1f} 微秒',38)
 else:
  label(im,960,137,'缓冲区回读',62)
  for j,s in enumerate(['计算','显存','CPU']):
   x=372+595*j
   d.rounded_rectangle((x-180,347,x+180,560),24,grey if i and j==2 else ink)
   label(im,x,452,s,56,white)
   if j<2:arrow(d,x+194,450,x+392,450,grey if j and i else blue)
  label(im,960,701,'每格 32 位     共 1 MiB' if not i else '待验证方案    GPU 直接使用面记录',49,jade)
 return im
