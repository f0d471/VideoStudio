from common import *
import numpy as np,moderngl as gl
from lab import origin,direction,path
from dock import state,names,colors
V=np.array
def unit(v):return v/np.linalg.norm(v)
vs="""#version 330
in vec3 a,n,mid,rgb,rad;
out vec3 N,C,P,L;
uniform mat4 M;
void main(){
 N=n; C=rgb; P=mid+a*rad; L=a;
 gl_Position=M*vec4(P,1);
}"""
fs="""#version 330
in vec3 N,C,P,L;
out vec4 col;
uniform vec3 eye;
uniform mat4 sun;
uniform sampler2D shadow;
uniform int style;
float hash(vec3 p){return fract(52.982*fract(dot(p,vec3(.06711,.00584,.0214))));}
void main(){
 vec3 dir=normalize(vec3(-.6,1,.42));
 vec3 uv=(sun*vec4(P,1)).xyz*.5+.5;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 s+=step(uv.z-.0012,texture(shadow,uv.xy+vec2(i,j)/2048.).x)/9.;
 vec3 v=eye-P;
 float dist=length(v);
 vec3 q=abs(L)*(1.-abs(N));
 float rim=max(max(q.x,q.y),q.z);
 vec3 pos=style==2?vec3(gl_FragCoord.xy/10.,0.):P*vec3(13.,23.,9.);
 float grain=hash(floor(pos))-.5;
 vec3 paint=C*(1.+.085*grain);
 float lit=max(0.,dot(N,dir));
 vec3 color=paint*(vec3(.52,.59,.77)+.09*N.y+vec3(.62,.55,.4)*lit*s);
 color+=vec3(.16,.13,.07)*pow(max(0.,dot(normalize(dir+normalize(v)),N)),16.)*s;
 float w=max(.012,fwidth(rim)*1.3);
 color=mix(color,color*.69+.055,smoothstep(1.-w,1.,rim)*.72);
 if(style!=3)color=mix(color,vec3(.91,.91,.99),smoothstep(6.,45.,dist)*.97);
 col=vec4(color,1.);
}"""
def basis(direction):
 f=unit(direction);r=unit(np.cross(f,[0,1,0]));u=np.cross(r,f)
 return V([r,u,f])
def matrix(eye,focus,zoom):
 b=basis(focus-eye)
 m=np.eye(4);m[:3,:3]=b;m[:3,3]=-b@eye
 return V([[zoom*912/1920,0,0,0],[0,zoom,0,0],[0,0,1.001,-.12],[0,0,1,0]])@m
def project(m,p):
 x,y,z,w=m@V([*p,1])
 return (int(960+960*x/w),int(456-456*y/w))
@cache(100)
def rgb(c):return tuple(a/255 for a in ImageColor.getrgb(c))
class Scene:
 def __init__(self):
  g=self.g=gl.create_standalone_context()
  self.f=g.simple_framebuffer((1920,912));self.z=g.depth_texture((2048,2048));self.z.compare_func=''
  self.shadow=g.framebuffer(depth_attachment=self.z)
  self.prog=g.program(vertex_shader=vs,fragment_shader=fs)
  self.depth=g.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
  a=[]
  for i in range(3):
   for j in [-1,1]:
    for x,y in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
     a.append([*np.roll([j,x,y],i),*np.roll([j,0,0],i)])
  b=g.buffer(V(a,'f4').tobytes());self.ob=g.buffer(reserve=36*65000)
  self.main=g.vertex_array(self.prog,[(b,'3f 3f','a','n'),(self.ob,'3f 3f 3f /i','mid','rad','rgb')])
  self.d=g.vertex_array(self.depth,[(b,'3f 12x','a'),(self.ob,'3f 3f 12x /i','mid','rad')])
  self.last=None
 def render(self,boxes,eye,focus,zoom,style=0,key=None):
  m=matrix(V(eye),V(focus),zoom)
  if key is None or self.last!=key:
   self.last=key
   self.ob.write(V(boxes,'f4').tobytes())
   sun=np.eye(4);sun[:3,:3]=np.diag([.065,.065,.018])@basis(V([.6,-1,-.42]))
   sun[:3,3]=-sun[:3,:3]@V([4,2,2])
   self.shadow.use();self.shadow.clear(depth=1);self.g.enable(gl.DEPTH_TEST)
   self.depth['M'].write(sun.T.astype('f4').tobytes());self.d.render(instances=len(boxes))
   self.prog['sun'].write(sun.T.astype('f4').tobytes())
  self.f.use();self.f.clear(.73,.87,.99)
  self.z.use(0);self.prog['eye'].value=tuple(eye);self.prog['style'].value=style
  self.prog['M'].write(m.T.astype('f4').tobytes())
  self.main.render(instances=len(boxes))
  im=Image.frombytes('RGB',(1920,912),self.f.read(),'raw','RGB',0,-1)
  result=canvas();result.paste(im)
  return result,m
@cache(1)
def engine():return Scene()
def block(x,y,z,s,h,w,c):return (x,y,z,s/2,h/2,w/2,*rgb(c))
@cache(6)
def valley(remove=False):
 r=random.Random(52);boxes=[]
 def b(*a):boxes.append(block(*a))
 b(9,-.3,3,80,.6,70,'#32b9ca')
 for x in range(-13,41):
  for z in range(-24,28):
   dis=abs(z-2-3*sin(x*.35))
   if dis<5+1.4*cos(.5*x) or -3<x<10 and -3<z<8:
    if r.random()<.13:b(x,.015,z,.08,.02,r.uniform(.2,1.7),'#88e3da')
    continue
   h=int((dis-4)*(.55+.28*sin(x*.5)+.15*cos(z*.9))+1.4*r.random())*.75+.35
   b(x+.5,h/2-1,z+.5,1,h+2,1,r.choice(['#79546b','#ae7061','#c68363']))
   b(x+.5,h+.04,z+.5,1,.18,1,r.choice(['#8ec963','#aad651','#d9ce5e','#68b76e']))
   if r.random()<.19:
    f=r.uniform(.65,1.55)
    b(x+.5,h+.6*f,z+.5,.22,1.4*f,.22,'#703d45')
    c=r.choice(['#137b70','#41934e','#dd5430','#ff8a21'])
    for i in range(3):b(x+.5,h+(1.25+.54*i)*f,z+.5,(1.35-.35*i)*f,.76*f,(1.35-.35*i)*f,c)
 for x in range(3,6):
  for z in range(1,4):
   for y in range(1,4):
    target=(x,y,z)==(4,3,2)
    if not(target and remove):b(x+.5,y+.5,z+.5,.994,.994,.994,'#ffa40d' if target else ['','#706083','#ad7867','#f6deab'][y])
 for x in [3.3,5.7]:
  for z in [1.3,3.7]:b(x,.51,z,.45,1.02,.45,'#743e47')
 # Torii on the opposite shore
 for x in [11,13]:
  for z in [4,8]:b(x,3,z,.47,6,.47,'#d94125')
  b(x,6,6,.63,.44,6,'#c33527');b(x,6.35,6,.8,.31,6.5,'#222f42')
 for x in range(8,36,5):b(x,12+r.random()*4,r.randint(-15,15),5,.45,8,'#ffffff')
 return boxes
def world(t,remove=False,style=0,show=True,dist=3.75):
 p=V(origin);v=V(direction);target=p+v*3.75
 a=ease(t)
 eye=(1-a)*p+a*V([2.4,8.,11.])+V([-2,2,0])*sin(a*pi)
 focus=p+v*(3.75-1.6*a)
 im,m=engine().render(valley(remove),eye,focus,1.65+.46*a,style,('v',remove))
 d=ImageDraw.Draw(im)
 if show and a<.01:
  d.ellipse((945,441,975,471),outline=ink,width=6);d.ellipse((948,444,972,468),outline=white,width=3)
 elif show and a>.49:
  start=project(m,p);end=project(m,p+v*dist)
  d.line((start,end),ink,11);d.line((start,end),'#fff473',6)
  for pt,c in [(start,blue),(end,red)]:
   x,y=pt;d.ellipse((x-14,y-14,x+14,y+14),c,white,4)
  if a>.94:
   label(im,start[0],start[1]-56,'相机',38,ink)
 return im
def plant(i,t,cam,swap=0):
 items,e,u=state(i,t,swap);boxes=[]
 def b(*a):boxes.append(block(*a))
 b(4,-.61,2,200,.3,200,'#d5dfdc')
 for j in range(-12,15):
  b(4+j*1.5,-.45,2,.014,.01,36,'#90a5ba');b(4,-.45,2+j*1.5,36,.01,.014,'#90a5ba')
 b(4,.1,2,3.2,.9,13,'#202f42')
 for j in range(33):b(4,.64,-4+j*.375,2.7,.15,.32,'#8197a2')
 for x in [2.5,5.5]:
  for z in [-3.6,-.8,2,4.8,7.6]:
   b(x,0,z,.25,1.5,.3,'#334a5b')
  b(x,.46,2,.24,.35,13.1,'#e3783a')
 for z in [.65,3.35]:b(2.34,.46,z,.12,.24,2.34,'#90efe1')
 for z in [-3.1,7.1]:
  b(5.7,2.6,z,.53,6.1,.52,'#48657b')
  b(4.4,5.45,z,3.5,.4,.68,'#1b3446')
  y=3.65 if z<0 else (2.6 if e['y'] else 4.45)
  b(4,(y+5.45)/2,z,.27,5.45-y,.27,'#9eb6b9')
  b(4,y,z,1.55,.36,2.05,'#e09929')
  for a in [-1,1]:b(4,y-.44,z+a*.96,1.25,.66,.17,'#3a4e60')
 for j,x,y in items:
  z=2+(x-240)/30;h=1.54+(147-y)/36*1.08
  b(4,h,z,1.65,1.64,1.7,colors[j])
  for a in [-1,1]:
   b(4,h,z+a*.67,1.68,1.68,.09,'#ffe7bb')
  b(3.16,h,z,.07,1.02,1.03,'#132336')
 im,m=engine().render(boxes,[-10,8,1+cam*2],[4,2.2,2],2.46,3)
 for j,x,y in items:
  a,b=project(m,[3.1,1.54+(147-y)/36*1.08,2+(x-240)/30])
  label(im,a,b,names[j],55,white)
 return im
