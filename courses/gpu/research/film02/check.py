import subprocess as sp,json,os,pathlib,math,hashlib,sys
from PIL import Image,ImageDraw
R=pathlib.Path('../../../../out/round2')
os.chdir(R)
movie='WaterPavilion-709.mp4'
timeline=json.loads(pathlib.Path('timeline.json').read_text(encoding='utf8'))
meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_chapters',movie]))
v,a=meta['streams'][:2]
delivery={k:v.get(k) for k in ('codec_name','pix_fmt','color_range','color_space','color_transfer','color_primaries')}
assert tuple(delivery.values())==('h264','yuv420p','tv','bt709','bt709','bt709'),delivery
total=sum(t['n'] for t in timeline.values())
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'24/1',total)
assert abs(float(a['duration'])-total/24)<1/24 and len(meta['chapters'])==10
rows=sum(len(t['parts']) for t in timeline.values())
assert len(pathlib.Path('film.srt').read_text(encoding='utf8').strip().split('\n\n'))==rows
stills={'home':.47,'wide':.57,'top':.95,'point':.91,'linear':.82,'multiply':.35,'ray':.82,'trace':.87,'edge':.75,'hold':.85,'stride':.9,'bench':.9,'repeat':.9,'large':.9,'judge':.92,'end':.53}
def ff(*args):sp.run(['ffmpeg','-v','error','-nostdin','-y',*args],check=True)
for key,u in stills.items():
 t=timeline[key]
 ff('-ss',str((t['start']+int(u*t['n']))/24),'-i',movie,'-frames:v','1','-q:v','2',key+'-film.jpg')
board=Image.new('RGB',(1500,4*281))
for i,k in enumerate(['home','wide','top','point','multiply','ray','trace','edge','hold','stride','bench','end']):
 board.paste(Image.open(k+'-film.jpg').resize((500,281)),(500*(i%3),281*(i//3)))
board.save('film.jpg',quality=94)
if 'quick' in sys.argv:sys.exit()
p=sp.run(['ffmpeg','-nostdin','-nostats','-xerror','-i',movie,'-vf','scale=320:180,blackdetect=d=0.04:pix_th=0.08','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True)
log=p.stderr.decode('utf8',errors='replace')
assert 'black_start:' not in log
qa=dict(frames=total,shots=len(timeline),subtitles=rows,duration=v['duration'],audio=a['duration'],chapters=len(meta['chapters']),sha256=hashlib.file_digest(open(movie,'rb'),'sha256').hexdigest(),sound=log.split('Summary:')[-1].strip())
qa['delivery']=delivery
pathlib.Path('qc.json').write_text(json.dumps(qa,indent=2))
print(qa)
