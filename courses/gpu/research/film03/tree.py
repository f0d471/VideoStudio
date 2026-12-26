from common import *
lanes=json.loads(Path('gpu.json').read_text())['lanes']
def tree(k,i,t):
 im=canvas();d=ImageDraw.Draw(im);d.rectangle((0,0,1920,911),'#101932')
 n=7 if k=='seven' and i<3 else 8
 if k=='pairs':level=[.43+ease(t)*.55,1,1+ease(t),2+ease(t)][i]
 elif k=='seven':level=[ease(t),1+ease(t),3,3][i]
 else:level=3
 title=dict(pairs='树形归约',depth='工作量与依赖深度',seven='七个输入' if n==7 else '两台加法器',total='并行归约')[k]
 label(im,960,98,title,58,white)
 nodes=[(218+j*210,230,j+1) for j in range(n)]
 for x,y,a in nodes:ball(im,x,y,48,a,blue)
 for h in range(3):
  new=[];p=ease(level-h)
  for j in range(0,len(nodes),2):
   pair=nodes[j:j+2]
   X=sum(z[0] for z in pair)/len(pair);Y=nodes[0][1]+190;v=sum(z[2] for z in pair)
   new.append((X,Y,v))
   if not p:continue
   special=k=='depth' and i==2 and j==0
   for x,y,a in pair:
    d.line((x,y+50,mix(x,X,p),mix(y+50,Y-51,p)),gold if special else '#7692ac',9 if special else 5)
   if p>.84:
    c=red if k=='seven' and i==3 and not h and j>2 else jade if len(pair)>1 else blue
    ball(im,X,Y,50,v,c)
    if k=='seven' and i==3:label(im,X+108,Y,'第'+str(1+int(j>2) if not h else h+2)+'步',31,white)
  nodes=new
 if k=='depth':
  if i<2:label(im,338,765,'4 + 2 + 1 = 7' if not i else '8 − 1 = 7',47,gold,1)
  else:label(im,1480,757,'3 轮',60,gold)
 if k=='total':label(im,1450,785,['3 轮','资源与通信','舍入误差'][i],47,gold)
 return im
def serial(i,t):
 im=canvas();d=ImageDraw.Draw(im);label(im,960,134,'顺序累加',63)
 jmax=1+int(6*ease(t)) if i==0 else 7
 for j in range(8):
  x=218+210*j;ball(im,x,311,58,j+1,blue)
  if j<=jmax:
   arrow(d,x,394,x,570,blue,7)
   if j:arrow(d,x-138,650,x-74,650,grey,6)
   ball(im,x,650,66,(j+1)*(j+2)//2,jade)
   if j:label(im,x,800,'+'+str(j+1),39,grey)
 return im
def bound(i,t):
 im=canvas();d=ImageDraw.Draw(im)
 label(im,960,116,'二元加法的覆盖范围',63)
 for j in range(min(4,i+2)):
  y=264+j*159
  label(im,376,y,f'{j} 轮',47)
  for a in range(2**j):ball(im,623+117*a,y,43,a+1,jade if j==i+1 else blue)
  label(im,1660,y,str(2**j),56,red,2)
 if i==3:label(im,960,861,'2 的轮数次方  ≥  输入个数',47,blue)
 return im
def hardware(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 if k=='warp':
  label(im,960,142,['输入数据','线程','线程束    Warp'][i],63)
  for a in range(32):
   x=281+194*(a%8);y=315+145*(a//8)
   if i:d.rounded_rectangle((x-83,y-58,x+83,y+58),10,'#d5e3e9')
   if i:label(im,x-48,y,a,30,grey,2)
   ball(im,x+(24 if i else 0),y,43,a+1,blue)
  return im
 if k=='shuffle':
  label(im,960,131,'线程束内的数据交换',60)
  for j in range(2):
   if j and i<3:break
   y=333+j*302
   for a,x in [(j,439),(16+j,1481)]:
    label(im,x,y-108,f'线程 {a}',45)
    ball(im,x,y,74,a+1,blue)
   if i>=1:
    arrow(d,1380,y,553,y,grey)
    ball(im,mix(1270,699,ease(t)) if i==1 else 699,y,58,17+j,jade)
   if i>=2:label(im,961,y+103,f'{1+j} + {17+j} = {18+2*j}',58,red,2)
  return im
 label(im,960,107,'GPU 实测    零号线程',58)
 jmax=[0,1,min(4,2+int(t*3)),4][i]
 for x,s in zip([216,600,945,1309,1698],['轮次','相隔线程数','原值','读入值','相加后']):label(im,x,235,s,43,grey)
 for j,row in enumerate(lanes[:jmax+1]):
  prev=lanes[j-1] if j else list(range(1,33))
  delta=16>>j;y=342+112*j
  for x,a in zip([216,600,945,1309,1698],[j+1,delta,prev[0],prev[delta],row[0]]):
   label(im,x,y,a,62,red if x==1698 else blue if j==jmax else ink,2)
 return im
def rounding(i,t):
 im=canvas();d=ImageDraw.Draw(im)
 label(im,960,133,'单精度浮点加法',64)
 label(im,960,285,'100000000   +   (−100000000)   +   1',62,ink)
 if i>=1:label(im,960,433,'(100000000 − 100000000) + 1 = 1',55,jade)
 if i>=2:
  arrow(d,265,631,1633,631,grey)
  for j,x in enumerate([470,1450]):
   d.line((x,595,x,660),ink,7);label(im,x,711,['−100000000','−99999992'][j],43)
  x=470+980/8*(1-ease(2*t-1) if i==2 else 0)
  d.ellipse((x-16,615,x+16,647),red)
  label(im,595,553,'−99999999',44,red)
 if i==3:label(im,960,851,'100000000 + (−100000000 + 1)   →   0',49,red)
 return im
def draw(k,i,t):
 if k in ['ptx','use']:return detail(k,i,t)
 if k=='eight':return serial(i,t)
 if k=='bound':return bound(i,t)
 if k in ['warp','shuffle','lanes']:return hardware(k,i,t)
 if k=='round':return rounding(i,t)
 return tree(k,i,t)
def detail(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 if k=='ptx':
  label(im,960,125,'PTX    线程束内归约',61)
  source=Path('reduce.ptx').read_text()
  lines=source.split('loop:\n')[1].split(' setp')[0].strip().splitlines()
  for j,s in enumerate(lines):
   y=292+j*103
   c=blue if (i-1==j or i==3 and j>=2) else grey
   if i and c==blue:d.rounded_rectangle((161,y-43,1760,y+43),10,'#dfeaea')
   d.text((213,y),s.strip(),font=font(51,2),anchor='lm',fill=c)
  label(im,960,828,['PTX    →    驱动编译    →    机器码','线程 0     x = 1       d = 16','y = 17       x = 1 + 17','写回 18       d = 8'][i],55)
 else:
  label(im,960,112,'第一轮的 32 个结果',60)
  for a,v in enumerate(lanes[0]):
   x=202+216*(a%8);y=282+135*(a//8)
   label(im,x-62,y,a,30,grey,2)
   ball(im,x+21,y,49,v,red if a==31 and i in (1,2) else jade if a<16 else grey)
  label(im,960,841,['线程编号与写回值','31 + 16 = 47    超出 0 到 31','32 + 32 = 64','下一轮只需编号 0 到 15 的结果'][i],49)
 return im
