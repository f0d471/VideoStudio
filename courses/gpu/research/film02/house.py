import numpy as np,moderngl as gl,math,random,sys,subprocess,json
from pathlib import Path
from PIL import Image,ImageDraw
root=Path('../../../../out/gpu/research/round2')
rng=random.Random(43); ctx=gl.create_standalone_context()
print(ctx.info['GL_RENDERER'],flush=True)
V=np.array
def unit(x):return x/np.linalg.norm(x)
verts=[]
def face(a,b,c,d,col,m=0):
 a,b,c,d=map(lambda p:V(p,dtype=float),(a,b,c,d))
 n=unit(np.cross(b-a,c-a))
 for p in (a,b,c,a,c,d):verts.append([*p,*n,*[i/255 for i in bytes.fromhex(col)],m])
def box(x,y,z,w,h,d,col,m=1):
 a=(x,y,z);b=(x+w,y,z);c=(x+w,y+h,z);e=(x,y+h,z)
 u,v,t,r=[(i,j,z+d) for i,j,k in (a,b,c,e)]
 for q in [(u,v,t,r),(a,b,v,u),(b,c,t,v),(c,e,r,t),(e,a,u,r),(a,e,c,b)]:face(*q,col,m)
def beam(a,b,w,col,m=1):
 a,b=V(a),V(b);z=unit(b-a);x=unit(np.cross(z,[0,0,1] if abs(z[2])<.99 else [1,0,0]))*w/2;y=np.cross(z,x)
 poly=[x+y,y-x,-x-y,x-y]
 for i,p in enumerate(poly):
  q=poly[i-1];face(a+q,a+p,b+p,b+q,col,m)
 face(*[a+p for p in poly],col,m);face(*[b+p for p in poly],col,m)
box(-3,-.2,-.34,7,5.4,.31,'cbb996',2)
for i in range(47):box(-3+i*.149,-.2,-.036,.145,5.4,.036,rng.choice(['c88e59','ba8152','cb9466']))
for x in [-2.53,-.55,1.55,3.53]:
 for y in [.46,4.54]:
  box(x-.14,y-.14,0,.28,.28,.14,'897967',2)
  box(x-.083,y-.083,.14,.166,.166,1.89,'9d4625')
  for j in range(3):box(x-.12-j*.055,y-.12-j*.055,1.76+j*.07,.24+j*.11,.24+j*.11,.064,'c08045')
  for s in [-1,1]:beam([x,y,1.48],[x+s*.5,y,1.94],.065,'8d4124')
 beam([x,.08,1.95],[x,4.92,1.95],.105,'813820')
for y in [.46,4.54]:
 box(-2.96,y-.08,1.88,6.92,.16,.14,'703522')
 for i in range(57):box(-2.8+i*.117,y,1.62,.023,.044,.26,'aa5b2d')
 for z in [1.62,1.75]:box(-2.8,y,z,6.6,.048,.033,'af6936')
for x in [-2.52,3.52]:
 for i in range(40):box(x,.5+i*.1,0,.04,.027,1.95,'a86335')
 for z in [.18,.37,1.35,1.66]:box(x,.5,z,.06,4,.04,'854526')
for i in range(35):box(-3+.2*i,0,2,.08,5,.09,'b87640')
box(-3,0,2.07,7,5,.05,'723921')
a,b,c,d,r,s=map(V,[[-3,0,2.12],[4,0,2.12],[4,5,2.12],[-3,5,2.12],[-1,2.5,3.58],[2,2.5,3.58]])
for i,(p,q,u,v) in enumerate([(a,b,s,r),(b,c,s,s),(c,d,r,s),(d,a,r,r)]):
 face(p,q,u,v,'b55432',3)
 for j in range(1,62):
  k=j/62;l=min(k,1-k);t=min(1,l*(3.5 if i%2==0 else 2))
  end=(1-k)*p+k*q+V([0,(1 if i==0 else -1)*2.5*t,1.46*t] if i%2==0 else [(-1 if i==1 else 1)*2*t,0,1.46*t])
  beam((1-k)*p+k*q,end,.042,rng.choice(['d97843','df8855','c56839']),3)
 beam(p,v,.092,'f3ac67',3)
beam(r,s,.14,'f2a55c',3)
for i in range(12):box(-.48,-.65-.45*i,-.19,1.96,.44,.16,'d2bf9e',2)
# scenery stays fixed
for i in range(95):
 x=rng.uniform(-19,19);y=rng.uniform(7,18)
 if abs(x)<4 and i%5:continue
 h=rng.uniform(.2,2)
 box(x,y,-1,1.7,1,h*.48,'65736a',5)
 if abs(x)<3:continue
 beam([x,y,-.6],[x,y,h+1.45],.09,'644032',5)
 for j in range(12):
  z=.1+j*(h+1.8)/12;w=(12-j)*.078
  dx=x+rng.uniform(-.55,.55);dy=y+rng.uniform(-.55,.55)
  for k in range(6):
   def branch(l):return [dx+w*math.cos(l*math.pi/3),dy+w*math.sin(l*math.pi/3),z]
   face(branch(k),branch(k+1),[dx,dy,z+.74],[dx,dy,z+.74],rng.choice(['254542','506a54','758058','38574c']),5)
for i in range(24):
 x=rng.choice([-1,1])*rng.uniform(6.4,10);y=rng.uniform(-3,6)
 box(x,y,-1,1,1,rng.random()+.35,'827b66',5)
face((-80,-80,-.38),(80,-80,-.38),(80,80,-.38),(-80,80,-.38),'428789',6)
buf=ctx.buffer(V(verts,'f4').tobytes())
vs="""#version 330
in vec3 p,n,col;in float m;uniform mat4 vp,light;uniform vec2 deform;
out vec3 P,N,C;out float M;out vec4 L;
void main(){P=p;N=n;C=col;M=m;if(m<4){P.x+=(p.x-.5)*deform.x+p.y*deform.y;N.x/=1.+deform.x;N.y-=N.x*deform.y;}
 L=light*vec4(P,1);gl_Position=vp*vec4(P,1);}"""
noise="""
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
"""
sky=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,.99999,1);}""",fragment_shader="""#version 330
in vec2 uv;out vec4 color;uniform float pitch;
"""+noise+"""
void main(){vec2 q=uv-vec2(0,pitch);vec3 c=mix(vec3(1,.899,.72),vec3(.53,.75,.78),smoothstep(.4,1.2,q.y));
 c+=vec3(.18,.11,.035)*exp(-9.*distance(q,vec2(.76,.71)));
 for(int i=0;i<4;i++){float k=float(i);float h=.56-.054*k+.19*noise(vec2(q.x*5.,k+55.))+.048*noise(vec2(q.x*24.,k))+.012*noise(vec2(q.x*115.,k));
 if(q.y<h)c=mix(vec3(.95,.86,.68),vec3(.15,.34,.37),.19+.145*k-1.25*max(0.,h-q.y));}
 color=vec4(mix(c,vec3(.99,.87,.7),1.-smoothstep(.1,.48,q.y)),1);}""")
quad=ctx.vertex_array(sky,[])
main=ctx.program(vertex_shader=vs,fragment_shader="""#version 330
in vec3 P,N,C;in float M;in vec4 L;uniform sampler2DShadow depth;uniform float t,style;uniform vec3 eye;out vec4 color;
"""+noise+"""
void main(){
vec3 n=normalize(N);if(dot(n,eye-P)<0.)n=-n;
vec3 lp=L.xyz*.5+.5;float vis=0.;
for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)vis+=texture(depth,lp+vec3(float(x)/2048.,float(y)/2048.,-.00085))/9.;
if(max(abs(L.x),abs(L.y))>.997)vis=1.;
float sun=vis*max(0.,dot(n,normalize(vec3(6,4,9))));
float diff=mix(sun,floor(sun*4.+.5)/4.,style);
vec3 c=C*(vec3(.56,.59,.65)+.13*n.z+diff*vec3(.62,.54,.39));
float brush=noise(P.xy*vec2(34,3)+P.z*vec2(2,9));
if(M==1.)c*=.90+.2*noise(vec2((P.x+P.y*.12)*166.,P.z*4.));
if(M==3.)c*=.85+.19*smoothstep(.0,.09,fract(P.z*9.));
if(M==6.){float w=noise(P.xy*vec2(3.,33.)+vec2(t*.31,t*.9)); c=mix(vec3(.10,.32,.34),vec3(.5,.71,.65),vis*.76+w*.24);c+=.26*smoothstep(.79,.99,w);c+=.16*pow(1.-abs(normalize(eye-P).z),4.);}
c*=1.+(.045+.14*style)*(brush-.5);
float fog=smoothstep(8.,32.,distance(eye,P));
color=vec4(mix(c,vec3(.99,.87,.7),fog*.98),1);}""")
shadow=ctx.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
obj=ctx.vertex_array(main,[(buf,'3f 3f 3f 1f','p','n','col','m')])
cast=ctx.vertex_array(shadow,[(buf,'3f 24x 1f','p','m')])
size=(1920,1080)
depth=ctx.depth_texture((2048,2048));depth.repeat_x=depth.repeat_y=False
sm=ctx.framebuffer(depth_attachment=depth)
fbo=ctx.simple_framebuffer(size,samples=4);out=ctx.simple_framebuffer(size)
def view(e,g):
 f=unit(g-e);x=unit(np.cross(f,[0,0,1]));m=np.eye(4);m[:3,:3]=[x,np.cross(x,f),-f];m[:3,3]=-m[:3,:3]@e;return m
light=np.diag([.092,.092,-.05,1.])@view(V([6.,6.,9.]),V([0.,2.,0.]));light[2,3]-=.55
def mat(p,k,m):p[k].write(m.T.astype('f4').tobytes())
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def render(k,u,style=.45):
 pitch=0;deform=(0,0);focal=1.9
 if k in ('home','wide','top'):
  t={'home':u*.38,'wide':.38+u*.62,'top':1}[k]
  pull=smooth(t/.79);rise=smooth((t-.43)/.57)
  eye=V([.5+6.8*rise,2.7-12*pull,1.24+6.3*smooth((t-.52)/.48)]);g=V([.5,3.9-1.4*rise,1.24+rise*.21]);pitch=rise*.54
  if k=='top':
   b=smooth(u*1.39);angle=math.atan2(6.8,11.8)*(1-b)
   dist=math.hypot(6.8,11.8)*(1-b)+.001*b
   eye=V([.5+dist*math.sin(angle),2.5-dist*math.cos(angle),7.54+4.46*b])
   g=V([.5,2.5,1.45+.85*b]);pitch+=b
 elif k=='camera':
  eye=V([.5,-5+u*5,1.14]);g=V([.5,4,1.14])
 else:
  b=smooth(u) if k=='back' else 1
  deform=(.58*b,.13*b)
  eye=V([.5+6.8*(1-b)+.32*b,-9.3+12*smooth((u-.21)/.79),1.24+6.3*smooth((1-u-.52)/.48)]);g=V([.5+.32*b,2.5+1.4*b,1.45-.21*b]);pitch=.54*(1-b)
  if k=='end':eye=V([.82,2.7,1.24])
 proj=V([[focal*9/16,0,0,0],[0,focal,0,0],[0,0,-1.001,-.06],[0,0,-1,0]])
 ctx.enable(gl.DEPTH_TEST)
 sm.use();sm.clear();mat(shadow,'vp',light);shadow['deform'].value=deform;cast.render()
 fbo.use();fbo.clear();sky['pitch'].value=pitch;quad.render(vertices=3)
 mat(main,'vp',proj@view(eye,g));mat(main,'light',light)
 main['eye'].value=tuple(eye);main['t'].value=u*9;main['style'].value=style;main['deform'].value=deform
 depth.use();obj.render();ctx.copy_framebuffer(out,fbo)
 image=Image.frombytes('RGB',size,out.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 if k=='top' and u>.7:
  pen=ImageDraw.Draw(image,'RGBA')
  def screen(v):
   q=proj@view(eye,g)@np.append(v,1)
   return (960+960*q[0]/q[3],540-540*q[1]/q[3])
  dots=list(map(screen,[[-3,0,2.12],[4,0,2.12],[4,5,2.12],[-3,5,2.12],[-1,2.5,3.58],[2,2.5,3.58]]))
  for i,j in [(0,1),(1,2),(2,3),(3,0),(0,4),(3,4),(1,5),(2,5),(4,5)]:
   pen.line([dots[i],dots[j]],(255,248,213,int(250*smooth((u-.79)*7))),5)
  for i,(x,y) in enumerate(dots):
   radius=13*smooth((u-.7-.022*i)*16)
   if radius>1:pen.ellipse([x-radius,y-radius,x+radius,y+radius],'#aa3e20' if i==2 else '#183a3f','#fff7dc',4)
 return image
if __name__=='__main__':
 if len(sys.argv)==1:
  for k in ['home','wide','top','back','end']:
   for i in range(3):render(k,i/2).resize((480,270)).save(root/f'{k}{i}.jpg',quality=90)
 else:
  tl=json.loads((root/'timeline.json').read_text(encoding='utf8'))
  for k in sys.argv[1:]:
   count=tl['wide' if k.startswith('test') else k]['n']
   if k.startswith('test'):count=96
   pipe=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 24 -i - -c:v h264_nvenc -preset p4 -cq 15 -pix_fmt yuv420p'.split()+[str(root/(k+'.mp4'))],stdin=subprocess.PIPE)
   for j in range(count):
    img=render('wide',.72+.28*j/count,float(k[-1])*.5) if k.startswith('test') else render(k,j/(count-1))
    pipe.stdin.write(img.tobytes())
   pipe.stdin.close();assert pipe.wait()==0;print(k,flush=True)
