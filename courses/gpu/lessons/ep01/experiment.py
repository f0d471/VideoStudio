"""Run the original compute code without executing its benchmark or touching its files."""
import ast,itertools,json,hashlib
from pathlib import Path
import moderngl as gl
import numpy as np
source=Path('../../research/film03/mesh.py').read_text(encoding='utf8')
nodes=ast.parse(source).body
g=gl.create_standalone_context(require=430)
shader=g.compute_shader(next(n.value.args[0].value for n in nodes if isinstance(n,ast.Assign) and n.targets[0].id=='shader'))
fn=next(n for n in nodes if isinstance(n,ast.FunctionDef) and n.name=='run')
exec(compile(ast.Module([fn],type_ignores=[]),'mesh.py','exec'))
buf=g.buffer(reserve=108)
buf.bind_to_storage_buffer(0)
cells=list(itertools.product(range(3),repeat=3))
def compute(hole,mode=0):
 run(3,hole,mode)
 result=buf.read()
 values=np.frombuffer(result,dtype='<u4').tolist()
 stone=set(cells)-{hole}
 for i,p in enumerate(cells):
  expected=0
  if p in stone:
   for a in range(3):
    for sign in [-1,1]:
     q=list(p);q[a]+=sign
     if tuple(q) not in stone:expected+=2**(2*a+(sign>0))
  assert expected==values[i],(hole,i,p,expected,values[i])
 return values
old=compute((-5,-5,-5))
for h in cells:
 compute((-5,-5,-5))
 assert compute(h,1)==compute(h)
new=compute((1,2,1))
assert old[13]==0 and new[13]==8 and new[16]==0
stale=old.copy();stale[16]=0
base=[int(c) for row in ['1111111111','1111111111','1111881111','1118778111','1118888111','1116666111','1119999111','1166666611','3333333333','3333333333'] for c in row]
a=[30 if x==1 else 85 if x==8 else 10*x for x in base]
light=g.compute_shader("""#version 430
layout(local_size_x=1) in;
layout(std430,binding=0) buffer Light {uint v[];};
void main(){uint i=gl_GlobalInvocationID.x; v[i]=min(99u,v[i]+20u);}""")
pixels=g.buffer(np.array(a,dtype='<u4').tobytes())
pixels.bind_to_storage_buffer(0)
light.run(100);g.memory_barrier()
b=np.frombuffer(pixels.read(),dtype='<u4').tolist()
assert b==[min(99,x+20) for x in a]
data=dict(gpu=g.info['GL_RENDERER'],version=g.info['GL_VERSION'],mesh_sha256=hashlib.sha256(source.encode()).hexdigest(),old=old,new=new,stale=stale,a=a,b=b,count=b.count(99))
print(data)
Path('trace.json').write_text(json.dumps(data,indent=2))
