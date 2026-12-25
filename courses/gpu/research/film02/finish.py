from pathlib import Path
import json,subprocess,os,sys
os.chdir('../../../../out/round2')
tl=json.loads(Path('timeline.json').read_text(encoding='utf8'))
def run(*args):subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*args],check=True)
def time(f):
 x=round(f*100/24)
 return f'{x//360000}:{x//6000%60:02}:{x//100%60:02}.{x%100:02}'
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Text,Microsoft YaHei,46,&H00141613,&H00000000,&H80F6F9FB,&H00000000,0,0,0,0,100,100,0,0,1,0.9,0,2,40,40,59,1
Style: Film,Microsoft YaHei,46,&H00EBF8FF,&H00000000,&H500D221C,&H90000000,0,0,0,0,100,100,0,0,1,2,1,2,40,40,59,1
Style: Title,SimSun,100,&H00E7F8FF,&H00000000,&H200B1D17,&H90000000,0,0,0,0,100,100,6,0,1,3,2,5,20,20,30,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def event(a,b,style,words):
 global ass
 ass+=f'Dialogue: 0,{time(a)},{time(b)},{style},,0,0,0,,{words}\n'
event(0,71,'Title',r'{\fad(450,440)\pos(960,437)\fs120}水 榭')
event(0,71,'Title',r'{\fad(600,440)\pos(960,590)\fs52}一座建筑，如何成为一次计算？')
total=sum(t['n'] for t in tl.values())
event(total-78,total-3,'Title',r'{\fad(540,550)\pos(960,560)\fs54}建筑  ·  矩阵  ·  GPU')
chapters={'home':'水榭','point':'坐标与几何','linear':'矩阵与线性变换','camera':'透视投影','batch':'程序与数组','thread':'GPU 线程与乘加','rtl':'寄存器与时钟','shape':'矩阵乘法与访存','reuse':'复用与并行度','return':'回到水榭'}
meta=';FFMETADATA1\ntitle=水榭 · 一座建筑，如何成为一次计算？\n'
paths=''
for key,z in tl.items():
 start=z['start']
 if key in chapters:
  end=next((tl[b]['start'] for b in chapters if tl[b]['start']>start),total)
  meta+=f"[CHAPTER]\nTIMEBASE=1/24\nSTART={start}\nEND={end}\ntitle={chapters[key]}\n"
 for a,b,s,l,n in z['parts']:
  event(start+a+l,start+a+l+n+2,'Film' if key in ('home','wide','top','back','end','camera') else 'Text',s)
 paths+=f"file '{key}.mp4'\nduration {z['n']/24:.9f}\n"
Path('captions.ass').write_text(ass,encoding='utf8')
Path('chapters.txt').write_text(meta,encoding='utf8')
Path('concat.txt').write_text(paths,encoding='utf8')
if 'sample' in sys.argv:
 for name in ('dry','mix'):
  run('-i','home.mp4','-i',name+'.wav','-shortest','-c:v','copy','-c:a','aac',name+'.mp4')
 run('-i','test0.mp4','-i','test1.mp4','-i','test2.mp4','-filter_complex','[0:v][1:v][2:v]hstack=inputs=3,scale=2880:540','-c:v','h264_nvenc','-cq','16','styles.mp4')
 run('-i','styles.mp4','-vf','scale=1500:-1','-frames:v','1','variants.jpg')
 sys.exit()
for key,z in tl.items():
 probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',key+'.mp4'])
 assert int(probe)==z['n'],(key,probe,z['n'])
run('-f','concat','-safe','0','-i','concat.txt','-i','mix.wav','-i','chapters.txt','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-vf',f"setpts=N/(24*TB),ass=captions.ass,fade=t=in:d=0.42:color=0xfbf6e9,fade=t=out:st={(total-15)/24}:d=0.6:color=0xfbf6e9,format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','24','-c:v','h264_nvenc','-preset','p4','-cq','17','-b:v','0','-c:a','aac','-b:a','160k','-movflags','+faststart','WaterPavilion-709.mp4')
print('frames',total)
