"""Instanced relief, world-space pigments and a separate cutaway lens."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path('../../research/film03').resolve()))
from common import *
import numpy as np, moderngl as gl
trace=json.loads(Path('trace.json').read_text())
cells=list(itertools.product(range(3),repeat=3))
V=np.array
def norm(a):return a/np.linalg.norm(a)
def basis(v):
 f=norm(v);r=norm(np.cross(f,[0,1,0]))
 return V([r,np.cross(r,f),f])
@cache(100)
def rgb(c):return tuple(i/255 for i in ImageColor.getrgb(c))
def box(x,y,z,w,h,d,c,bits=63):return [x,y,z,w/2,h/2,d/2,*rgb(c),bits]
VS="""#version 430
in vec3 vertex,normal,center,radius,pigment;
in float bits;
uniform mat4 vp;
out vec3 N,P,C,Q;
void main(){
 N=normal;Q=vertex;P=center+radius*vertex;C=pigment;
 int j=(N.y!=0.?2:N.z!=0.?4:0)+(N.x+N.y+N.z>0.?1:0);
 gl_Position=(int(bits)&(1<<j))==0 ? vec4(3,3,3,1) : vp*vec4(P,1);
}"""
FS="""#version 430
in vec3 N,P,C,Q;
uniform mat4 sun;
uniform vec3 eye;
uniform int stage;
uniform sampler2D shade;
out vec4 color;
float hash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
void main(){
 vec3 v=eye-P;
 if(dot(v,N)<=0.)discard;
 vec3 u=(sun*vec4(P,1)).xyz*.5+.5;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 s+=step(u.z-.00078,texture(shade,u.xy+vec2(i,j)/2048.).r)/9.;
 vec3 d=normalize(vec3(-.75,1.,.48));
 vec3 a=abs(Q)*(1.-abs(N));
 float e=max(a.x,max(a.y,a.z));
 float g=hash(floor(P*vec3(9,23,10)));
 vec3 c=C*(.95+.08*g+.045*(hash(floor(P*4.))-0.5));
 vec3 ink=c*(vec3(.52,.59,.76)+.08*N.y+vec3(.64,.56,.40)*s*max(dot(d,N),0.));
 float edge=smoothstep(1.-max(.017,1.35*fwidth(e)),1.,e);
 ink=mix(ink,ink*.63+.035,edge*.82);
 ink+=vec3(.16,.13,.07)*s*pow(max(dot(normalize(d+normalize(v)),N),0.),20.);
 if(stage==0){
 if(P.y<.012 && N.y>.9){
 float h=hash(floor(P*vec3(2,1,8)));
 ink=mix(vec3(.035,.46,.63),vec3(.26,.85,.83),.23+.36*h+.18*sin(P.z*.6)+.22*s);
 ink+=vec3(.52,.36,.21)*smoothstep(.973,1.,h);
 }
 ink=mix(ink,vec3(.75,.89,.97),smoothstep(10.,51.,length(v))*.98);
 }
 color=vec4(ink,1);
}"""
@cache(1)
def island():
 r=random.Random(187)
 B=[]
 def b(*x):B.append(box(*x))
 b(0,-.2,0,160,.4,160,'#2088ab')
 for v in [-1,1]:b(1.39*v,.1,0,.22,.24,3,'#593c43')
 for cx,cz,size in [(-7,-6,4.6),(6,-12,5),(-17,-18,6),(16,-7,4),(0,-28,8),(-6,3,2.1),(9,2,2)]:
  for i in range(-int(size),int(size)+1):
   for j in range(-int(size),int(size)+1):
    x,z=cx+i,cz+j
    l=size-math.hypot(i,j)+r.uniform(-.7,.7)
    if l<0:continue
    h=.25+int(l*(.45 if cz==-6 else 1))* .77
    b(x,h/2-.1,z,1,h+.2,1,r.choice(['#826281','#5d506b','#935e5a']))
    b(x,h,z,1,.23,1,r.choice(['#e9c777','#f7ca75'] if l<.85 else ['#93bc52','#53a674','#bad84c']))
    if r.random()<.19 and l>1 and (cz!=-6 or l<2):
     s=r.uniform(.64,1.5)
     b(x,h+s*.6,z,.21,s*1.3,.23,'#6b3d30')
     for a in range(3):
      w=(1.22-.33*a)*s
      b(x,h+(1.02+a*.48)*s,z,w,.63*s,w,['#115668','#178772','#50af6f'][a])
    elif r.random()<.29:
     b(x+.14,h+.22,z,.22,.28,.22,r.choice(['#ff7851','#fff6bd']))
 for x,z in [(-7,-6)]:
  for i in range(15):
   w=2.15-.055*i
   b(x,2+i*.39,z,w,.4,w,'#ee492e' if i//4%2 else '#fff1cf')
   if i in [2,7,12]:b(x,2+i*.39,z+w/2,.32,.48,.1,'#18354d')
  for y,w,h,c in [(7.82,2.45,.28,'#18354d'),(8.45,1.45,1,'#ffca42'),(9,2,.25,'#a93525'),(9.3,1.34,.4,'#de4234'),(9.6,.65,.27,'#ff6034'),(10,.09,.72,'#213044')]:b(x,y,z,w,h,w,c)
  for i,j in itertools.product([-1,1],repeat=2):b(x+.71*i,8.45,z+.71*j,.1,1.1,.1,'#254054')
  b(x+.51,10.24,z,1,.4,.07,'#ec3624')
 for z in [-4,4.5]:
  x=3 if z<0 else -3.4
  b(x,.24,z,1.7,.36,.77,'#b34324');b(x,1,z,.06,2,.08,'#81472a')
  for i in range(6):b(x+.35-i*.042,.65+i*.215,z,.78-i*.1,.21,.07,'#fff3c9')
 for i in range(44):
  b(r.uniform(-40,40),r.uniform(7,15),r.uniform(-41,-24),r.uniform(2,10),r.uniform(.42,1.7),3,'#fffbed')
 return B
def stone(j):return '#ffae23' if j==16 else '#269fec' if j==13 else ['#c28f71','#e6b985','#fff1c2'][cells[j][1]]
def rock(j,spread=0,bits=63,c=None):
 x,y,z=cells[j]
 return box((x-1)*(1+spread*.21),.72+y*(1+spread),(z-1)*(1+spread*.21),1,1,1,c or stone(j),bits)
@cache(1)
def engine():
 g=gl.create_standalone_context(require=430)
 f=g.simple_framebuffer((1920,912))
 z=g.depth_texture((2048,2048));z.compare_func=''
 shadow=g.framebuffer(depth_attachment=z)
 prog=g.program(vertex_shader=VS,fragment_shader=FS)
 depth=g.program(vertex_shader=VS,fragment_shader='#version 430\nvoid main(){}')
 verts=[]
 for i,j in itertools.product(range(3),[-1,1]):
  for x,y in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
   verts.append([*np.roll([j,x,y],i),*np.roll([j,0,0],i)])
 b=g.buffer(V(verts,'f4').tobytes());ob=g.buffer(reserve=40*9000)
 main=g.vertex_array(prog,[(b,'3f 3f','vertex','normal'),(ob,'3f 3f 3f 1f /i','center','radius','pigment','bits')])
 ds=g.vertex_array(depth,[(b,'3f 3f','vertex','normal'),(ob,'3f 3f 12x 1f /i','center','radius','bits')])
 g.enable(gl.DEPTH_TEST)
 return g,f,z,shadow,prog,depth,ob,main,ds
def project(m,p):
 x,y,z,w=m@V([*p,1])
 return round(960+960*x/w),round(456-456*y/w)
last=None
def render(B,az,alt,dist,target=(0,1.8,0),center=960,zoom=2.55,stage=1):
 global last
 g,f,z,shadow,prog,depth,ob,main,ds=engine()
 data=V(B,'f4').tobytes()
 if data!=last:
  last=data;ob.write(data)
  sun=np.eye(4);sun[:3,:3]=np.diag([.057,.057,.018])@basis(V([.75,-1,-.48]))
  shadow.use();shadow.clear(depth=1)
  depth['vp'].write(sun.T.astype('f4').tobytes());ds.render(instances=len(B))
  prog['sun'].write(sun.T.astype('f4').tobytes())
 eye=V(target)+dist*V([sin(az)*cos(alt),sin(alt),cos(az)*cos(alt)])
 m=np.eye(4);m[:3,:3]=basis(target-eye);m[:3,3]=-m[:3,:3]@eye
 m=V([[zoom*912/1920,0,center/960-1,0],[0,zoom,0,0],[0,0,1.001,-.12],[0,0,1,0]])@m
 f.use();f.clear(*(rgb(paper) if stage else (.52,.81,.97)))
 prog['eye'].value=tuple(eye);prog['stage'].value=stage
 prog['vp'].write(m.T.astype('f4').tobytes());z.use(0);main.render(instances=len(B))
 im=canvas();im.paste(Image.frombytes('RGB',(1920,912),f.read(),'raw','RGB',0,-1))
 return im,m
@cache(4)
def coast(mode):
 return island()+[rock(i,0,v) for i,v in enumerate(trace[mode]) if v]
def view(mode='old',az=.46,alt=.88,dist=7,target=2.25):
 return render(coast(mode),az,alt,dist,(0,target,0),stage=0)
if __name__=='__main__':
 for k,a,d in [('old',.24,14),('stale',1.43,5),('new',1,5)]:
  im,m=view(k,.36,a,d);im.resize((760,427)).save('../../../../out/gpu/lessons/ep01/'+k+'.jpg')
