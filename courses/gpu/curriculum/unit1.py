"""Independent CPU oracle + replay of the archived Intel GL measurements."""
from itertools import product
from statistics import median
from pathlib import Path
import json

DIR = Path(__file__).parent
DELTAS = [(a,b,c) for a,b,c in product((-1,0,1), repeat=3) if abs(a)+abs(b)+abs(c)==1]

def neighbors(p):
    return {tuple(a+b for a,b in zip(p,d)) for d in DELTAS}

def update(cells,p):
    return neighbors(p)-cells if p in cells else set()

def trial(n,p):
    grid=set(product(range(n),repeat=3))
    assert p in grid
    before={x:update(grid,x) for x in grid}
    rest=grid-{p}
    candidates=({p}|neighbors(p)) & grid
    after=before.copy()
    for x in candidates:
        after[x]=update(rest,x)
    assert after=={x:update(rest,x) for x in grid}
    # Count using shared faces independently.
    counts=[]
    for volume,data in [(grid,before),(rest,after)]:
        shared=sum(len(neighbors(x)&volume) for x in volume)//2
        counts.append(sum(map(len,data.values())))
        assert counts[-1]==6*len(volume)-2*shared
    return [len(candidates),*counts]

def reduce_counts(x):
    rows=[x]
    while len(x)>1:
        x=[sum(x[i:i+2]) for i in range(0,len(x),2)]
        rows.append(x)
    return rows

def run():
    for n in range(1,6):
        for p in product(range(n),repeat=3):
            trial(n,p)
    assert trial(3,(1,2,1))==[6,54,58]
    assert trial(4,(0,3,0))==[4,96,96]
    assert trial(4,(1,1,1))==[7,96,102]
    src=json.loads((DIR/'../research/film03/mesh.json').read_text())
    stats={}
    for key,records in src.items():
        if not key.startswith('('): continue
        stats[key]=[]
        for mode in (0,1):
            rows=[x for x in records if x[0]==mode]
            assert len(rows)==11
            stats[key].append([median(x[i] for x in rows) for i in (1,2)])
    assert stats['(64, (32, 63, 32))']==[[439816,3002000],[20176,2852700]]
    a=[-2,3,1,-4,2,5,-1,4]
    b=[max(x,0) for x in a]
    assert reduce_counts(b)[-1]==[15]
    return dict(renderer=src['renderer'],median_ns=stats,inputs=a,levels=reduce_counts(b),
                top=trial(3,(1,2,1)),corner=trial(4,(0,3,0)),inside=trial(4,(1,1,1)))

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
