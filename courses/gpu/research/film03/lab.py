import json, csv, time, math, itertools, statistics
from pathlib import Path
import numpy as np
def trace(d,s):
 q=[];r=w=0;events=[];pending=0
 for line in csv.reader(Path(f'q{d}{s}.csv').read_text().splitlines()):
  i,n,rd,wr,x,y,ok,t,g,h,N,R,W,H=map(int,line)
  assert (n,rd,wr,h)==(len(q),r,w,q[0] if q else 0)
  assert not pending or x==pending
  before=q.copy()
  pop=bool(q and y)
  ready=len(q)<d or (s and pop)
  push=bool(x and ready)
  assert (ok,t,g)==(ready,push,pop)
  pending=x if not push else 0
  if pop:assert q.pop(0)==h;r=(r+1)%d
  if push:q.append(x);w=(w+1)%d
  assert (N,R,W,H)==(len(q),r,w,q[0] if q else 0)
  events.append(dict(i=i,b=before,q=q.copy(),rd=rd,wr=wr,R=R,W=W,x=x,y=y,ready=ok,push=t,pop=g))
 assert len(events)==205
 return events
Q={(d,s):trace(d,s) for d in [2,3,5] for s in range(2)}
assert [e['q'] for e in Q[2,0][:5]]==[[1],[1,2],[1,2],[2],[3]]
assert Q[2,1][3]['q']==[2,3] and Q[3,0][2]['q']==[1,2,3]
origin=(.5,5.8,.4);direction=(1,-.48,.5)
def ray(o,v,n):
 grid=list(map(math.floor,o))
 dt=[1/abs(a) if a else math.inf for a in v]
 steps=[1 if a>0 else -1 for a in v]
 times=[(g+(a>0)-p)/a if a else math.inf for g,p,a in zip(grid,o,v)]
 for i in range(n):
  t=min(times)
  if not math.isfinite(t):return
  for j,a in enumerate(times):
   if abs(a-t)<1e-10:
    grid[j]+=steps[j];times[j]+=dt[j]
  yield round(t,6),tuple(grid)
path=list(ray(origin,direction,8))
assert path[-1]==(3.75,(4,3,2)),path
assert list(ray((.5,.5,1),(-1,-1,0),1))==[(.5,(-1,-1,1))]
assert list(ray((0,0,0),(0,0,0),3))==[]
directions=[tuple(s if j==i else 0 for j in range(3)) for i in range(3) for s in [-1,1]]
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def faces(world):return {(p,v) for p in world for v in directions if add(p,v) not in world}
def erase(world,buf,p):
 world.remove(p)
 for v in directions:
  a=add(p,v)
  if a in world:buf.add((a,tuple(-x for x in v)))
  else:buf.remove((p,v))
def study():
 report={}
 for n in [3,26]:
  w=set(itertools.product(range(n),repeat=3))
  for p in [(n//2,n-1,n//2),(0,n-1,0)]:
   base=faces(w);local=[];full=[]
   for _ in range(11):
    a=w.copy();b=base.copy()
    t=time.perf_counter_ns();erase(a,b,p);m=time.perf_counter_ns();c=faces(a);e=time.perf_counter_ns()
    assert b==c
    local.append(m-t);full.append(e-m)
   report[str((n,p))]=[len(base),len(b),len(base-b),len(b-base),local,full]
   print(n,p,len(base),len(b),statistics.median(local),statistics.median(full))
 lanes=json.loads(Path('gpu.json').read_text())['lanes']
 assert [a[0] for a in lanes]==[18,52,120,256,528]
 for n in range(1,258):
  a=list(range(n));depth=ops=0
  while len(a)>1:
   ops+=len(a)//2;depth+=1;a=[sum(a[i:i+2]) for i in range(0,len(a),2)]
  assert a==[n*(n-1)//2] and depth==(n-1).bit_length() and ops==n-1
 x=np.float32(1e8);one=np.float32(1)
 assert (x-x)+one==1 and x+(-x+one)==0
 print(path)
 Path('checks.json').write_text(json.dumps(dict(mesh=report,ray=path,fifo=[e[:5] for e in Q.values()]),indent=1))
if __name__=='__main__':study()
