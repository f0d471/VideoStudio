"""Independent checks of frozen evidence, not a replay of experiment.py."""
import json,hashlib,math
from pathlib import Path
from itertools import product
from score import script,out,voice,asset_path
t=json.loads(Path('trace.json').read_text())
src=Path('../../research/film03/mesh.py').read_text('utf8')
assert hashlib.sha256(src.encode()).hexdigest()==t['mesh_sha256']
guide=Path('../../../../../Raw/AI_Infra/GPU_Architecture/07_studio/intro.html')
ref=json.loads(Path('../../references/library.json').read_text('utf8'))['intro.html']
assert hashlib.sha256(guide.read_bytes()).hexdigest()==ref['sha256']
for s in ['a serial sequence of operations','total throughput']:
 assert s in guide.read_text('utf8')
for s in ["shader['n']=n","shader['hole']=hole","shader.run(1 if mode else (n**3+63)//64)","g.memory_barrier()","result=buf.read()","int i=int(gl_GlobalInvocationID.x);","if (i >= (localOnly==1 ? 7 : n*n*n)) return;","if(solid(p)) for(int j=0;j<6;j++) if(!solid(p+dirs[j]))mask |= 1u<<j;","masks[i]=mask;"]:
 assert s in src
# Closed-form surface for a solid cube; add inward faces around one specified gap.
def expected():
 old=[(x==0)+2*(x==2)+4*(y==0)+8*(y==2)+16*(z==0)+32*(z==2) for x,y,z in product(range(3),repeat=3)]
 stale=old.copy();stale[16]=0
 new=stale.copy()
 for j,v in [(7,2),(25,1),(13,8),(15,32),(17,16)]:new[j]+=v
 return old,stale,new
for name,w,count in zip(['old','stale','new'],expected(),[54,53,58]):
 assert t[name]==w and sum(x.bit_count() for x in w)==count
assert len(t['a'])==100 and all(0<=x<=99 for x in t['a'])
assert [99 if x>=79 else x+20 for x in t['a']]==t['b']
assert sum(v>=79 for v in t['a'])==t['count']==12
assert {i for i,x in enumerate(t['b']) if x==99}=={24,25,33,36,43,44,45,46,63,64,65,66}
cues=json.loads(Path('timeline.json').read_text('utf8'))
assert [x[:3] for x in cues]==[[k,i,s] for k,a in script.items() for i,s in enumerate(a)]
f=0
hashes=json.loads(Path('voices.json').read_text())
for k,i,s,b,l,n,h in cues:
 assert b==f and l>=2 and h>=3 and n>0
 p=asset_path(voice,k,i,s)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[p.name]
 f+=l+n+h
print('reference, code excerpts, 81 masks, 100 pixels, 12 locations,',len(cues),'clips,',f,'frames OK')
