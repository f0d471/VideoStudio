"""Separate compute experiment. GPU writes one six-bit surface mask per cell."""
import moderngl as gl,numpy as np,json,time,statistics
from lab import Path,faces,erase,itertools,directions
g=gl.create_standalone_context(require=430)
shader=g.compute_shader("""#version 430
layout(local_size_x=64) in;
layout(std430,binding=0) buffer Masks { uint masks[]; };
uniform int n;
uniform ivec3 hole;
uniform int localOnly;
const ivec3 dirs[6]=ivec3[6](ivec3(-1,0,0),ivec3(1,0,0),ivec3(0,-1,0),ivec3(0,1,0),ivec3(0,0,-1),ivec3(0,0,1));
bool solid(ivec3 p){
 return all(greaterThanEqual(p,ivec3(0)))&&all(lessThan(p,ivec3(n)))&&any(notEqual(p,hole));
}
void main(){
 int i=int(gl_GlobalInvocationID.x);
 if (i >= (localOnly==1 ? 7 : n*n*n)) return;
 ivec3 p=ivec3(i/n/n,(i/n)%n,i%n);
 if (localOnly==1){
 p=hole;
 if(i>0)p+=dirs[i-1];
 if(any(lessThan(p,ivec3(0)))||any(greaterThanEqual(p,ivec3(n))))return;
 i=(p.x*n+p.y)*n+p.z;
 }
 uint mask=0u;
 if(solid(p)) for(int j=0;j<6;j++) if(!solid(p+dirs[j]))mask |= 1u<<j;
 masks[i]=mask;
}""")
def run(n,hole,mode):
 shader['n']=n;shader['hole']=hole;shader['localOnly']=mode
 shader.run(1 if mode else (n**3+63)//64);g.memory_barrier()
def case(n,hole):
 buf=g.buffer(reserve=n**3*4);buf.bind_to_storage_buffer(0)
 a=set(itertools.product(range(n),repeat=3));b=faces(a);erase(a,b,hole)
 answer=np.zeros((n,n,n),dtype=np.uint32)
 for p,v in b:answer[p]|=1<<directions.index(v)
 data=[]
 for i in range(26):
  mode=i%2
  run(n,(-5,-5,-5),0);g.finish()
  timer=g.query(time=True)
  t=time.perf_counter_ns()
  with timer:run(n,hole,mode)
  result=buf.read()
  dt=time.perf_counter_ns()-t
  assert result==answer.tobytes()
  if i>3:data.append([mode,timer.elapsed,dt])
 buf.release()
 for m in [0,1]:print(n,hole,m,[statistics.median(r[k] for r in data if r[0]==m) for k in (1,2)])
 return data
report=dict(renderer=g.info['GL_RENDERER'],version=g.info['GL_VERSION'])
for n in (3,26,64):
 for h in [(n//2,n-1,n//2),(0,n-1,0)]:
  report[str((n,h))]=case(n,h)
Path('mesh.json').write_text(json.dumps(report))
