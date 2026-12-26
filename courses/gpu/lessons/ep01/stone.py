from sea import *
def text(im,x,y,s,n=52,c=ink,b=1,w=1800):label(im,x,y,s,n,c,b,w)
def line(im,p,q,c=ink,w=4):ImageDraw.Draw(im).line((*p,*q),c,w)
def ring(im,p,r,c=gold,w=6):ImageDraw.Draw(im).ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),outline=c,width=w)
def sheet(im,x,y,title,old,active=False,width=408):
 d=ImageDraw.Draw(im);u=width/3
 text(im,x,y-width/2-82,title,52)
 for a,b in itertools.product(range(3),repeat=2):
  p=x+(a-1)*u;q=y+(b-1)*u;l=u/2-4
  pick=a==b==1
  d.rectangle((p-l,q-l,p+l,q+l),('#faa72c' if old else ink) if pick else '#e0e5df')
  text(im,p,q,int(old or not pick),u*.56,white if pick and not old else ink,2)
 if active:ring(im,(x,y),int(u*.44),red)
def thumb(im,x,y,mode,w=760,h=500,az=.48,alt=.94):
 a,m=view(mode,az,alt,6.2,2.3)
 im.paste(a.crop((320,36,1600,876)).resize((w,h)),(x-w//2,y-h//2))
def cross(im,p):
 for a in [-1,1]:
  for b in [0,1]:
   x,y=p
   t=(x+10*a*b,y+10*a*(1-b));q=(x+37*a*b,y+37*a*(1-b))
   line(im,t,q,ink,10);line(im,t,q,white,5)
def imagepair(im,i,t):
 for a,k in enumerate(['old','new']):
  x=500+a*920
  thumb(im,x,450,k,878,577)
  text(im,x,816,['按下之前','更新之后'][a],49,blue if i==a+2 else ink)
 if i>=5:text(im,960,71,'CPU' if i==5 else 'CPU    /    GPU',67,ink,2)
def flags(im,x,y,v,focus=-1,w=112):
 for j,s in enumerate('左右下上后前'):
  a=x+(j-2.5)*w
  text(im,a,y-90,s,40,blue if j==focus else ink)
  ImageDraw.Draw(im).rectangle((a-w/2+4,y-50,a+w/2-4,y+50),blue if j==focus else '#dce5e6')
  text(im,a,y,(v>>j)&1,66,white if j==focus else ink,2)
def slab(cut=False,drop=False,gap=0):
 return [rock(j,gap) for j,p in enumerate(cells) if not(cut and p[2]!=1 or drop and j==16)]
def diagram(i,t,cut=False):
 removed=i>=4 and (i>4 or t>.55)
 l=ease(t*1.6) if i==0 else 1
 B=slab(True,removed)
 if i==0:
  for j,p in enumerate(cells):
   if p[2]!=1 and l<1:
    a=rock(j);a[0]+=7*(p[2]-1)*l;B.append(a)
 im,m=render(B,.18*(1-l),.16,5.6,(0,1.72,0),627)
 if i>=1:
  x,y=project(m,(0,2.22,.5))
  if i>=2:
   line(im,(x-112,y),(x+112,y),red,10)
   line(im,(x+112,y),(1200,y),red,3)
   text(im,1460,y,'缺少顶面' if removed else '接触面',56,red)
  text(im,1450,674,'旧清单',45,grey)
  text(im,1450,767,'上方标记   0',59,blue)
 return im
def draw(k,i,t):
 if k=='bay':
  u=ease(t) if i==0 else 1
  a=ease(t/.66) if i==1 else int(i>=2)
  b=ease(t) if i==3 else 0
  im,m=view('new' if i>1 or i==1 and t>=.84 else 'old',.13+.22*u+.47*b,.12+.24*u+.76*a-.36*b,18-7*u-5.6*a,3.7-1.13*u)
  if i==1 and t>.25:cross(im,project(m,(0,3.22,0)))
  return im
 if k=='frame':
  im=canvas()
  if i<2:
   for j in range(3):
    x=348+612*j
    thumb(im,x,442,'new',580,380,.1+j*.65)
    text(im,x,709,'第'+str(j+1)+'帧',41,blue if i and j==1 else grey)
   if i:ring(im,(960,709),84,blue,4)
  else:imagepair(im,i,t)
  return im
 if k=='layers':
  a=ease(t) if i==1 else int(i>1)
  im,m=render(slab(False,False,a*.88),.6,.5,8.8,(0,2.65,0),660)
  if i>=2:
   sheet(im,1420,516,'顶层地图',True)
   p=project(m,(1.21,4.98,0))
   line(im,p,(1138,431),blue,4);line(im,(1138,431),(1184,431),blue,4)
  else:text(im,1410,444,'地图',86)
  if i==4:text(im,1420,832,'1   石头       0   空格',40,grey)
  return im
 if k in ['click','again']:
  old=k=='click' and (i<3 or i==3 and t<.65)
  im=canvas()
  thumb(im,532,469,'old' if old else 'new',924,610,0,1.569)
  sheet(im,1410,482,'顶层地图',old,(k=='again' and i<3 or k=='click' and 1<=i<4),501)
  if i>0 or k=="again":cross(im,(532,469))
  text(im,532,841,'第一次按下' if k=='click' else '第二次按下',48)
  if k=='again' or i>=2:text(im,1410,840,'有石头' if old else '空格',47,blue)
  return im
 if k=='task':
  im=canvas()
  for j in range(2):
   y=265+j*375
   text(im,207,y,'第'+('一' if j==0 else '二')+'次',46)
   for l,v in enumerate([1-j,0]):
    x=530+l*1010
    thumb(im,x,y,'old' if v else 'new',427,281,0,1.565)
    text(im,x+245,y,v,68,ink,2)
   arrow(ImageDraw.Draw(im),856,y,1258,y,blue if i==3 else ink,6)
   text(im,1054,y-63,'挖同一格',41,blue if i==3 else grey)
  for j,s in enumerate(['原状态','输入','新状态']):text(im,[530,1054,1540][j],64,s,47,blue if i==j+2 else ink)
  if i==5:text(im,960,861,'计算任务',57)
  return im
 if k=='stale':
  f=i+ease(t)
  im,m=view('old' if f<1.43 else 'stale',.32,1.05+.47*ease((f-1)*.7),6.6-2.1*ease(f*.38),2.55)
  if i>=2:ring(im,project(m,(0,3.22,0)),222,'#fc7241',7)
  return im
 if k=='cut':return diagram(i,t)
 if k in ['flag','test']:
  u=(ease(t) if i==1 else int(i>=2)) if k=='flag' else 1-(ease(t) if not i else 1)
  drop=k=='test' and (i>2 or i==2 and t>.55)
  v=8 if drop and (i>3 or i==3 and t>.67) else 0
  B=slab(True,drop)
  for a in B:
   if a[0]==0 and abs(a[1]-1.72)<.01:a[2]+=u*.6
   else:
    for j in [3,4,5]:a[j]*=1-u
  im,m=render(B,.05+.63*u,.17+.4*u,5.6-2.16*u,(0,1.72,.6*u),548)
  text(im,1378,286,'表面标记',61)
  if k=='test' or i>=2:
   ex= k=='flag' and i==3
   flags(im,1378,538,8 if ex else v,3 if drop or ex else -1)
   if ex or drop:
    p=project(m,(0,2.22,.47+u*.18))
    line(im,p,(934,215),blue,4);line(im,(934,215),(1130,215),blue,4)
    text(im,1378,723,'上方有空气' if drop else '示例    画顶面',46,blue)
  return im
 if k=='fix':
  mode='stale' if i==0 and t<.32 else ('floor' if i==0 else 'new')
  if mode=='floor':trace['floor']=trace['stale'].copy();trace['floor'][13]=trace['new'][13]
  a=ease((i+t-1)/2)
  return view(mode,-.77+1.67*a,1.44-.59*ease((i+t)*.6),4.5+.63*a,2.55)[0]
 if k=='chain':
  im=canvas()
  sheet(im,340,480,'地图',False,False,360)
  if i!=1:
   B=slab(True,True)
   a,m=render(B,.08,.28,9.94,(0,1.7,0))
   im.paste(a.crop((700,180,1220,726)),(700,180))
   text(im,960,162,'表面',49)
   flags(im,960,802,8,3,77)
   arrow(ImageDraw.Draw(im),551,460,680,460,grey,5)
  if i==0 or i>=3:
   thumb(im,1570,473,'new',603,397)
   text(im,1570,218,'图像',49)
   arrow(ImageDraw.Draw(im),1211,460,1264,460,grey,5)
   if i>=4:
    crop=im.crop((1518,415,1622,519)).resize((18,18))
    im.paste(crop.resize((306,306),0),(1417,320))
    for a in range(19):
     line(im,(1417+a*17,320),(1417+a*17,626),ink,1)
     line(im,(1417,320+a*17),(1723,320+a*17),ink,1)
    text(im,1570,770,'像素',46,blue)
  return im
 if k=='return':
  u=ease((i+t-3)/3)
  return view('new' if i>=2 or i==1 and t>.55 else 'old',.31+.36*sin((i+t)*.71),1.05-.89*u,6.6+12*u,2.45+1.38*u)[0]
