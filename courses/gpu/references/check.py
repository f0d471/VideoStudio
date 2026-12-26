"""Read-only integrity check. Never downloads, executes or repairs third-party code."""
from pathlib import Path
import json, hashlib, os, subprocess, sys
base=Path(__file__).resolve().parent
root=base.parents[2]
raw=Path(os.getenv('GPU_RAW',root.parent/'Raw/AI_Infra/GPU_Architecture'))
sys.path.insert(0,str(root/'tools'))
from voice_asset import required

def read(path):
    return json.loads((base/path).read_text(encoding='utf8'))

def verify(path, expected):
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(f'Missing or drifted: {path}')

def git(p,*args):
    return subprocess.check_output(['git','-c','safe.directory='+p.resolve().as_posix(),'-C',str(p),*args],text=True).strip()

lib=read('library.json')
for k,v in lib.items():
    verify(raw/v['path'],v['sha256'])
for line in (base/'public.tsv').read_text(encoding='utf8').splitlines():
    k,url,_=line.split('\t')
    if lib[k]['url']!=url:raise ValueError(k)
v=raw/'05_open_rtl/vortex'
pins=read('vortex.json')
for sub,sha in {'.':pins['commit'],**pins['deps']}.items():
    if git(v/sub,'rev-parse','HEAD')!=sha:raise ValueError(sub)
    if sub!='.' and sha not in git(v,'ls-tree','HEAD',sub):raise ValueError(sub)
voices=read('../research/voices.json')
for key,val in voices.items():verify(root/key,val)
for n in (2,3):
    for path in required(base/f'../research/film0{n}/script.txt',root/f'assets/voice/round{n}'):
        if path.relative_to(root).as_posix() not in voices:raise ValueError(path)
data=json.loads(subprocess.check_output([sys.executable,'-B',base/'../curriculum/unit1.py']))
if data!=read('../curriculum/replay.json'):raise ValueError('unit1 drift')
print(f'{len(lib)} files, Vortex + {len(pins["deps"])} pins, {len(voices)} voice clips, CPU oracle & timer replay OK')
