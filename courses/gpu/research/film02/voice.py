import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/"tools"))
from voice_asset import asset_path
import asyncio, edge_tts, pathlib, hashlib
root=pathlib.Path('../../../../assets/voice/round2')
root.mkdir(parents=True,exist_ok=True)
async def run():
 for line in pathlib.Path('script.txt').read_text(encoding='utf8').splitlines():
  key,words=line.split('|')
  for i,s in enumerate(words.split('/')):
   p=asset_path(root,key,i,s)
   if p.exists() and p.stat().st_size>800:continue
   for attempt in range(5):
    try:
     await edge_tts.Communicate(s,'zh-CN-YunyangNeural',rate='+0%').save(str(p)+'.tmp')
     pathlib.Path(str(p)+'.tmp').replace(p)
     print(p,flush=True)
     break
    except Exception as e:
     print(e,flush=True)
     if attempt==4:raise
     await asyncio.sleep(2+attempt)
asyncio.run(run())
