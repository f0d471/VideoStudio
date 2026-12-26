from stone import *
def rows(im,lines,active,x=1320,y=327,pitch=108,w=1030,size=53):
 for j,s in enumerate(lines):
  if not s:continue
  c=blue if j==active else grey if active>=0 else ink
  text(im,x,y+j*pitch,s,size,c,2,w)
  if j==active:
   line(im,(x-60,y+j*pitch+45),(x+60,y+j*pitch+45),gold,6)
def cube(im,focus=13,nums=0,az=.61,mode='new'):
 B=[]
 for j,p in enumerate(cells):
  if j==16 and mode=='new' and not nums:continue
  a=rock(j,.49 if nums else .07,c=stone(j) if not nums else '#ebebe3' if j!=focus else '#ffb029')
  if nums:
   a[0]*=1.72;a[2]*=1.26
   if nums==1 and j>focus:continue
  B.append(a)
 a,m=render(B,az,.65 if not nums else .47,8.1 if not nums else 10.5,(0,1.82 if not nums else 2.28,0),443)
 im.paste(a.crop((0,0,858,912)))
 if nums:
  for j,b in enumerate(B):
   p=project(m,(b[0],b[1],b[2]+.52))
   text(im,*p,j,33,ink,2)
def flow(im,states,n,x=1000,y=276,spacing=150):
 for j,s in enumerate(states):
  if j>n:break
  yy=y+spacing*j
  if j:arrow(ImageDraw.Draw(im),x,yy-spacing+40,x,yy-40,grey,4)
  text(im,x,yy,s,57,blue if n==j else ink,1,865)
def ribbon(im,x,y,values,active=-1,w=74):
 d=ImageDraw.Draw(im)
 for j,v in enumerate(values):
  a=x+w*j;c=blue if j==active else '#d6e2e5'
  d.rectangle((a-w/2+3,y-36,a+w/2-3,y+36),c)
  text(im,a,y,v,41,white if j==active else ink,2)
def lanes(im,heading,seq=True,f=1,y=352):
 text(im,258,y,heading,57)
 for j in range(12):
  row,col=(0,j) if seq else divmod(j,4)
  x=464+col*(109 if seq else 178)
  yy=y+row*98
  if not seq:x+=row*40
  u=min(1,max(0,f*(12 if seq else 4)-col))
  d=ImageDraw.Draw(im)
  d.rectangle((x,yy-34,x+91,yy+34),'#d5e1e2')
  if u:d.rectangle((x,yy-34,x+91*u,yy+34),blue if seq else jade)
  text(im,x+45,yy,j+1,36,white if u>.5 else ink,2)
def timeline(im,i,t,k):
 d=ImageDraw.Draw(im)
 text(im,960,112,'调亮与统计' if k=='apply' else '结果读回',67)
 for j,y in enumerate([320,618]):
  text(im,212,y,['CPU','GPU'][j],62,ink,2)
  line(im,(353,y),(1745,y),'#aebbbe',4)
 if k=='apply':
  phase=i+ease(t)
  events=[(360,320,295,'原图与提交',0),(702,618,515,'逐个像素调亮',1),(766,320,363,'处理鼠标操作',2),(1285,320,191,'读回',3),(1495,320,226,'统计',3.55)]
 else:
  phase=[1.4,1.69,2.5,3.7,5,5][i]
  events=[(360,320,216,'提交',0),(632,618,480,'计算标记',.68),(1188,320,196,'读回',2.92),(1420,320,296,'准备绘制',4)]
 for x,y,w,s,start in events:
  if phase<=start:continue
  u=min(1,(phase-start)*2.5)
  d.rounded_rectangle((x,y-54,x+w*u,y+54),8,blue if y==320 else jade)
  if u>.72:text(im,x+w/2,y,s,43,white,1,w-15)
 if phase>1.05:arrow(d,585 if k=='read' else 653,377,700 if k=='read' else 750,554,ink,6)
 if phase>=2.25 and k=='read':text(im,1390,618,'新值可见',46,jade)
 if phase>=3.2:arrow(d,1104 if k=='read' else 1190,558,1240 if k=='read' else 1333,384,ink,6)
 text(im,948,826,'先后关系示意',35,grey,0)
def teach(k,i,t):
 im=canvas();q=i+ease(t)
 if k=='cpu':
  if i<2:
   thumb(im,960,330,'new',776,480)
   text(im,545,765,'CPU',105,blue,2);text(im,1375,765,'GPU',105,jade,2)
   if i:text(im,960,765,'读取   判断   运算',49)
  else:
   cube(im,mode='old' if i==2 else 'new')
   text(im,1340,151,'CPU   控制程序',65)
   flow(im,['接收按键','更新地图','准备检查 27 格'],i-2,1340,346)
 elif k=='batch':
  cube(im)
  text(im,1351,150,['逐格检查','计算顺序','同一张地图','不同的写入位置','并行检查'][i],59)
  for a in range(3):
   j=[13,12,14][a]
   if i==1 and t>.48:j=[12,13,14][a]
   y=346+a*162
   text(im,958,y,'格 '+str(j),44)
   arrow(ImageDraw.Draw(im),1058,y,1160,y,grey,5)
   ribbon(im,1222,y,[(trace['new'][j]>>b)&1 if i or t*3>a else '·' for b in range(6)],3 if j==13 else -1)
   if i>=3:text(im,1741,y,'['+str(j)+']',43,jade,2)
  if i>=2:text(im,1345,835,'同一份输入',42,jade)
 elif k in ('host','submit'):
  cube(im,mode='new')
  text(im,1354,119,'CPU   主机程序',59)
  a=i-3 if k=='host' else (2 if i>=4 else -1)
  rows(im,["shader['n']=n","shader['hole']=hole",'shader.run(1 if mode else (n**3+63)//64)' if k=='submit' else ''],a,1354,301,122,1008)
  if k=='host' and i>=2:
   text(im,1354,624,'n = 3',65,ink,2)
   if i>=4:text(im,1354,766,'hole = (1, 2, 1)',65,blue,2)
   if i==5:
    for j,s in enumerate(['左右','高度','前后']):text(im,1194+156*j,856,s,37,grey)
  if k=='host' and i>=3:
   im.paste(canvas().crop((0,0,840,911)))
   B=slab(True,True)
   a,m=render(B,0,.04,6.45,(0,1.8,0),434)
   im.paste(a.crop((0,0,820,911)))
   for j in range(3):
    x,y=project(m,(j-1,.72,.5))
    text(im,x,815,j,43,ink,2)
    x,y=project(m,(-1, .72+j,.5))
    text(im,86,y,j,43,ink,2)
   text(im,435,89,'中间剖面',49)
   if i>=4:
    x,y=project(m,(0,2.72,.5));ring(im,(x,y),69,red)
    text(im,x,y,'空',44,red)
  if k=='submit':
   im.paste(canvas().crop((0,0,818,911)))
   text(im,437,155,'CPU',64,blue,2)
   text(im,437,264,'3     (1, 2, 1)',54,ink,2)
   line(im,(437,327),(437,634),grey,4)
   if i>=2:
    ImageDraw.Draw(im).rectangle((195,417,679,509),ink)
    text(im,437,463,'OpenGL',53,white,2)
   if i>=4:
    arrow(ImageDraw.Draw(im),437,531,437,657,jade,7)
    text(im,437,743,'GPU',66,jade,2)
   text(im,1354,696,'OpenGL' if i<4 else 'mode = 0     →     shader.run(1)',48,jade,2)
   if i>=4:text(im,1354,805,'一组工作',47)
 elif k=='device':
  j=min(26,int(t*27)) if i==2 else 2 if i==4 else (8 if t<.45 else 17) if i==5 else 13
  if i>=4:
   for a in range(3):
    x=350+a*610
    text(im,x,126,['左','中','右'][a],53)
    for y,z in itertools.product(range(3),repeat=2):
     p=a*9+y*3+z
     X=x+(z-1)*147;Y=475+(1-y)*147
     v=i>=6 or i==5 and p<=8+int(9*ease(t)) or i==4 and p<=int(t*8)
     ImageDraw.Draw(im).rectangle((X-68,Y-68,X+68,Y+68),gold if i==6 and p==(9 if t<.3 else 12 if t<.5 else 13) else '#d3e4e8' if v else '#e7ece8')
     if v:text(im,X,Y,p,61,ink,2)
   text(im,960,831,'从后往前，再从下往上' if i<6 else '9   +   3   +   1   =   13',57,blue,2 if i==6 else 1)
  else:
   if i==2:
    for z in range(27):
     x=135+74*(z%9);y=309+151*(2-z//9)
     if z<=j:
      ImageDraw.Draw(im).rectangle((x-33,y-41,x+33,y+41),gold if z==j else '#d5e1ea')
      text(im,x,y,z,39,ink,2)
    text(im,432,820,'每个切片九格',44,grey)
   else:cube(im)
   text(im,1350,128,'GPU   计算程序',62)
   rows(im,['void main()','int i=int(gl_GlobalInvocationID.x);','if (i >= (localOnly==1 ? 7 : n*n*n)) return;' if i>=3 else ''],min(i,2) if i!=2 else 1,1351,305,123,1014)
   if i>=1:text(im,1350,756,['','工作编号   i',f'i = {j}','全量检查    i ≥ 27 时退出'][i],55,blue)
 elif k=='write':
  im,m=render(slab(True,True),.11,.25,6.8,(0,1.65,0),444)
  text(im,1333,132,'GPU   编号 13',58)
  rows(im,['if(solid(p))','for(int j=0;j<6;j++)','if(!solid(p+dirs[j]))','mask |= 1u<<j;','masks[i]=mask;'],min(4,i),1340,258,106,955)
  if i==5:
   im.paste(canvas().crop((0,0,813,912)))
   for h in range(3):
    text(im,421,160+259*h,'masks['+str(12+h)+']',48,blue if h==1 else grey,2)
    ribbon(im,185,275+259*h,[(trace['new'][12+h]>>j)&1 for j in range(6)],3 if h==1 else -1,95)
  elif i>=1:
   p=project(m,(0,1.72,.53));target=project(m,(0,2.72,.53))
   arrow(ImageDraw.Draw(im),*p,*target,blue,8)
   text(im,447,154,'空格',46,blue)
  flags(im,1340,854,trace['new'][13] if i>=3 else 0,3,103)
 elif k=='read':
  if i==5:
   thumb(im,505,437,'new',880,646)
   text(im,1412,259,'编号 13',63)
   flags(im,1412,578,trace['new'][13],3)
  elif i in (2,3):
   text(im,954,128,'结果读回',69)
   rows(im,['g.memory_barrier()','result=buf.read()'],i-2,963,336,171,1320,75)
   text(im,960,763,['后续读取能看见新值','数据可用后返回'][i-2],56,jade)
  else:timeline(im,i,t,k)
 elif k=='guide' or k=='rate' and i<2:
  text(im,960,137,'CUDA Programming Guide',63,grey,3)
  text(im,960,261,'CPU 与 GPU 的设计目标',74)
  for j,(who,en,cn) in enumerate([('CPU','a serial sequence of operations','按顺序执行的一串操作'),('GPU','total throughput','总吞吐量')]):
   y=465+j*266
   c=blue if not j else jade
   if j!=(k=='rate') and (k=='rate' or i>=2):c=grey
   text(im,378,y,who,81,c,2)
   text(im,1110,y,en,61,c,3)
   if k=='rate' or i>=2 and not j:text(im,1110,y+92,cn,46,c,0)
  if k=='guide' and i>=3:
   im=canvas();sheet(im,488,504,'地图',True,True,480)
   text(im,1370,154,'CPU',79,blue,2)
   flow(im,['读取原值   1','判断有无石头','写入新值   0'],min(2,int((i-3+t)*2.1)),1370,329)
 elif k=='rate':
  text(im,960,109,'总吞吐量',66)
  lanes(im,'逐个',True,t if i==2 else 1 if i==3 else min(1,t*1.42),312)
  if i>=3:lanes(im,'并行',False,t if i==3 else min(1,t*2.13),549)
  text(im,960,856,'同一段时间内完成的工作量  ·  示意' if i<4 else '逐个处理 12 份    /    三路各处理 4 份',39,grey,0)
 elif k=='cost':
  text(im,960,139,'一格的处理时间',68)
  for j,(who,parts) in enumerate([('CPU',['检查']),('GPU',['提交','检查','读回'])]):
   y=358+j*246;text(im,303,y,who,73,blue if not j else jade,2)
   for a,s in enumerate(parts):
    x=571+a*413
    if i==0 and s!='检查':continue
    if not i:x=571
    text(im,x,y,s,55)
    if a and i:arrow(ImageDraw.Draw(im),x-294,y,x-122,y,grey,5)
  if i>=2:text(im,960,827,'地图已经准备好    →    标记可以使用',48,blue)
  else:text(im,960,827,'处理步骤示意',40,grey)
 else:return photo(k,i,t)
 return im
def photo(k,i,t):
 im=canvas()
 if k=='apply' and i<4:
  timeline(im,i,t,k);return im
 d=ImageDraw.Draw(im)
 m=0 if k not in ('apply','direct') else 100
 if k=='photo' and i==3:m=int(100*t)
 if k=='photo' and i==4:m=100
 selected=24 if i>=2 else 0
 hits=[j for j,x in enumerate(trace['b']) if x==99]
 num=12 if k=='direct' else 12 if i==5 else round(12*ease(t*1.25))
 for j,v in enumerate(trace['a']):
  x=199+j%10*73;y=130+j//10*73
  if j<m:v=trace['b'][j]
  if k=='sample' and (j==0 and i>=1 or j==24 and i>=3):v=trace['b'][j]
  c=round(v*2.55)
  d.rectangle((x-36,y-36,x+36,y+36),(c,c,c))
  if k=='sample' and selected==j or k=='apply' and j in hits[:num]:ring(im,(x,y),34,red,6)
 if k=='sample':
  text(im,1362,211,'亮度上限   99',59)
  if i:text(im,1362,420,'30 + 20 = 50',76,blue,2)
  if i>=2:text(im,1362,585,'85 + 20 = 105',74,ink,2)
  if i>=3:text(im,1362,750,'写入   99',61,red)
 elif k=='apply':
  text(im,1370,255,'亮度为 99 的像素',55)
  text(im,1370,507,num,170,red,2)
 elif k=='direct':
  text(im,1360,151,'GPU',83,jade,2)
  flow(im,['调亮','新值可用','绘制'],min(2,i+1),1360,338)
 elif k=='ask':
  text(im,1360,169,'原图   100 个像素',57)
  flow(im,['CPU   准备亮度','GPU   调亮','CPU   统计'],2 if i else 0,1360,360)
 else:
  text(im,1370,160,'像素亮度',70)
  for j,s in enumerate(['10 × 10','0   —   99','每个值加 20，上限 99','统计最亮的像素']):
   if i>j:text(im,1370,327+j*141,s,55,blue if i==j+1 else ink)
 return im
