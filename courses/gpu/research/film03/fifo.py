from dock import *
from space import plant
def regs(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 idx={'ring':2,'wrap':max(0,i-1),'count':3,'swap':3,'cost':3,'three':2}[k]
 ev=Q[3 if k=='three' else 2,int(k in ['swap','cost'])][idx]
 change=k=='wrap' and i in (1,2) or k=='swap' and i>=2 or k=='three' and i>=1
 after=change and (i==3 or k=='three' and i==2 or t>=.52)
 q=ev['q' if after else 'b'];r=ev['R' if after else 'rd'];w=ev['W' if after else 'wr']
 length=3 if k=='three' else 2
 labels={'ring':['存储位置','寄存器','读指针与写指针'],'wrap':['初始状态','写入甲','写入乙','空与满'],'count':['占用计数器','占用计数器','队列已满','出队条件'],'swap':['入口条件','上升沿之前','上升沿','读出顺序'],'cost':['同址读写','组合路径','时钟周期'],'three':['容量','容量','容量']}
 label(im,960,120,labels[k][i],70)
 for j in range(length):
  x=960+(j-(length-1)/2)*396
  d.rounded_rectangle((x-172,334,x+172,600),20,'#dde5e6',ink,4)
  label(im,x,374,'寄存器  '+str(j),38,grey)
  a=(j-r)%length
  if a<len(q):
   v=q[a]
   d.rounded_rectangle((x-148,416,x+148,576),10,colors[v])
   label(im,x,498,names[v],80,ink if v==3 else white)
  if w==j:
   label(im,x,218,'写入位置',36,red);arrow(d,x,255,x,320,red)
  if r==j:
   label(im,x,718,'读取位置',36,blue);arrow(d,x,675,x,614,blue)
 if k in ['swap','cost','count','three']:
  if not after or k=='three' and i==2:ball(im,220,475,82,'丁' if after else '丙','#bc7115')
  if not after and k in ['three','swap']:arrow(d,317,475,540 if length==2 else 380,475,red)
  if k in ['swap','cost'] or k=='count' and i==3:
   arrow(d,1340,475,1502,475,blue)
   ball(im,1620,475,94,'甲',colors[1])
   label(im,1620,640,'已保存' if after else '下游输入',40)
 desc={'count':['占用量  =  2','2 + 写入数 − 取出数','2 / 2','队列非空  且  下游接收'],'swap':['有空位  或  本拍取出','零号输出   甲','下游保存甲      零号写入丙','乙   →   丙'],'cost':['读出旧值   甲','下游接收   →   取出   →   入口允许','信号传播时间   +   建立时间'],'three':['占用量   2 / 3','占用量   '+str(len(q))+' / 3','丁等待空位']}
 if k in desc:label(im,960,836,desc[k][i],48,blue)
 return im
def clock(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 if k=='edge':
  label(im,960,160,['时钟','上升沿','上升沿'][i],76)
  x=265+min(1,(t+i)/3)*1380
  for a in range(5):
   l=260+a*280
   d.line((l,580,l+135,580,l+135,350,l+280,350,l+280,580),blue,10)
   if l+135<x and i:
    arrow(d,l+135,568,l+135,341,red,10)
    label(im,l+135,684,str(a+1),56,red,2)
  d.line((x,297,x,620),gold,5)
  for y,n in [(350,1),(580,0)]:label(im,170,y,n,52)
 else:
  label(im,960,142,'入口握手',70)
  for j,(x,s) in enumerate([(360,'发送方'),(1560,'队列')]):
   d.rounded_rectangle((x-190,308,x+190,650),22,ink)
   label(im,x,396,s,53,white);label(im,x,535,'丙' if not j else ('满' if i==3 else '有空位'),54,gold)
  for j,s in enumerate(['数据有效   1','允许接收   '+str(int(i!=3))]):
   y=425+j*177
   if i>=j:
    label(im,960,y-58,s,46,blue if not j else jade)
    arrow(d,1347 if j else 573,y,573 if j else 1347,y,jade if j else blue,9)
  if i>=2:label(im,960,787,'保持丙，等待接收' if i==3 else '上升沿写入丙',51,red)
 return im
def draw(k,i,t,name):
 if k in ('vortex','guard'):return vortex(k,i,t)
 if k=='run':
  v={'FIFO':['pixel','pixel','pixel','pixel','plain','plain'],'hybrid':['pixel','pixel','factory','factory','plain','signal']}.get(name,[name]*6)[i]
  if v=='factory':return plant(i,t,(i+t)/6)
  if v=='plain':return plain(i,t)
  if v=='signal':return wave([0,1,2,3,3,4][i])
  return dock(i,t,i+t)
 if k=='wave':return wave([min(4,int(t*5)),min(4,2+int(t*3)),min(4,2+int(t*3)),4,-1][i],[-1,0,1,2,-1][i])
 if k in ['edge','hand']:return clock(k,i,t)
 if k=='cost' and i>0:return timing(i,t)
 if k in ['ring','wrap','count','swap','cost','three']:return regs(k,i,t)
 if k=='port':return dock(0 if not i else 1 if t<.5 else 2,min(1,t*2),i+t)
 if k=='queue':
  im=plain(3,0);im.paste(paper,(0,0,1920,247));label(im,960,146,['交货顺序','FIFO    先进先出队列','缓冲区'][i],68);return im
 if k=='end':return plant(3 if not i else 4,t if i<2 else 1,t,1)
 return dock(4 if k=='reveal' else 3,t,t)
def timing(i,t):
 im=canvas();d=ImageDraw.Draw(im)
 label(im,960,139,'组合路径' if i==1 else '时钟周期',66)
 for j,s in enumerate(['下游接收','确定取出','允许写入']):
  x=374+586*j
  d.rounded_rectangle((x-183,300,x+183,452),16,blue if t*3>=j else grey)
  label(im,x,376,s,53,white)
  if j<2:arrow(d,x+196,376,x+380,376,ink)
 label(im,960,588,'队列非空'+' '*24+'队列已满',42,grey)
 if i==2:
  d.line((260,832,260,690,1660,690,1660,832),ink,5)
  d.rectangle((263,709,263+1100*ease(t*2),750),blue)
  d.rectangle((1363,709,1657,750),red)
  label(im,810,813,'信号传播',45,blue);label(im,1510,813,'建立时间',45,red)
 return im
def vortex(k,i,t):
 im=canvas();d=ImageDraw.Draw(im)
 label(im,960,119,'Vortex    VX_fifo_queue.sv',59)
 if k=='vortex':
  for j,s in enumerate(['wr_ptr_r <= wr_ptr_r + ADDRW\'(push);','rd_ptr_r <= rd_ptr_r + ADDRW\'(pop);']):
   label(im,960,302+122*j,s,58,red if j==0 else blue,2)
  if i<2:
   label(im,960,663,'push   写入              pop   取出',56,ink)
  else:
   for h,n in enumerate([4,3]):
    if h and i<3:break
    y=600+h*175;label(im,350,y,str(n)+' 格',50)
    for j in range(n+1):
     x=640+j*245;ball(im,x,y,67,format(j%n,'02b'),red if j==n else blue)
     if j:arrow(d,x-160,y,x-89,y,ink)
 else:
  label(im,960,294,'~(push && ~pop) || ~full',75,red,2)
  label(im,960,458,'满队列上的仿真检查',50)
  for j in range(i+1):
   label(im,960,632+j*144,['写入 1        取出 0        报错','写入 1        取出 1        通过'][j],54,[red,jade][j])
 return im
